"""Private, content-addressed filesystem storage for judge test packages.

The configured root must be an administrator-controlled directory outside the web root.
Only digest-derived keys are accepted. Files are created with restrictive permissions,
without following symlinks, and are never extracted. Worker instances can use read-only
mode so they cannot create, replace, or change permissions on stored test packages.
"""

from __future__ import annotations

import fcntl
import hashlib
import hmac
import os
import re
import secrets
import stat
from pathlib import Path

MAX_STORED_PACKAGE_BYTES = 64 * 1024 * 1024
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _validate_digest(value: str) -> str:
    if not isinstance(value, str) or _SHA256_RE.fullmatch(value) is None:
        raise ValueError("SHA-256 digest must be 64 lowercase hexadecimal characters")
    return value


def _storage_key(digest: str) -> str:
    return f"sha256/{digest[:2]}/{digest}.zip"


class FilesystemTestPackageStorage:
    """Store immutable ZIP bytes below a private root using digest-derived keys."""

    def __init__(self, root: str | Path, *, read_only: bool = False) -> None:
        if os.name != "posix":
            raise RuntimeError("filesystem test-package storage currently requires POSIX")
        configured_root = Path(root).expanduser()
        self.read_only = read_only
        if read_only:
            if not configured_root.is_dir():
                raise FileNotFoundError("read-only test-package storage root does not exist")
        else:
            configured_root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.root = configured_root.resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("test-package storage root must be a directory")

    def _open_root(self) -> int:
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
        directory_fd = os.open(self.root, flags)
        if not self.read_only:
            os.fchmod(directory_fd, 0o700)
        return directory_fd

    def _open_child_directory(self, parent_fd: int, name: str, *, create: bool) -> int:
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
        if create:
            try:
                os.mkdir(name, mode=0o700, dir_fd=parent_fd)
            except FileExistsError:
                pass
        directory_fd = os.open(name, flags, dir_fd=parent_fd)
        if not self.read_only:
            os.fchmod(directory_fd, 0o700)
        return directory_fd

    def _open_digest_directory(self, digest: str) -> int:
        root_fd = self._open_root()
        try:
            first = self._open_child_directory(root_fd, "sha256", create=not self.read_only)
        finally:
            os.close(root_fd)
        try:
            return self._open_child_directory(first, digest[:2], create=not self.read_only)
        finally:
            os.close(first)

    @staticmethod
    def _read_file_at(directory_fd: int, name: str) -> bytes:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        file_fd = os.open(name, flags, dir_fd=directory_fd)
        try:
            info = os.fstat(file_fd)
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_size > MAX_STORED_PACKAGE_BYTES
                or stat.S_IMODE(info.st_mode) & 0o077
                or info.st_nlink != 1
            ):
                raise ValueError("stored test package is not a private regular file")
            chunks: list[bytes] = []
            remaining = info.st_size
            while remaining:
                chunk = os.read(file_fd, min(1024 * 1024, remaining))
                if not chunk:
                    raise ValueError("stored test package ended unexpectedly")
                chunks.append(chunk)
                remaining -= len(chunk)
            if os.read(file_fd, 1):
                raise ValueError("stored test package exceeds its declared size")
            return b"".join(chunks)
        finally:
            os.close(file_fd)

    def put(self, archive_bytes: bytes, *, expected_sha256: str) -> str:
        """Persist bytes only when their digest matches; return an immutable storage key."""
        if self.read_only:
            raise PermissionError("test-package storage is read-only")
        digest = _validate_digest(expected_sha256)
        if not isinstance(archive_bytes, bytes) or not archive_bytes:
            raise ValueError("test package must be non-empty bytes")
        if len(archive_bytes) > MAX_STORED_PACKAGE_BYTES:
            raise ValueError("test package exceeds the storage size limit")
        actual = hashlib.sha256(archive_bytes).hexdigest()
        if not hmac.compare_digest(actual, digest):
            raise ValueError("test package SHA-256 digest does not match")

        directory_fd = self._open_digest_directory(digest)
        final_name = f"{digest}.zip"
        temporary_name = f".{digest}.{secrets.token_hex(16)}.tmp"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        file_fd: int | None = None
        try:
            file_fd = os.open(temporary_name, flags, 0o600, dir_fd=directory_fd)
            view = memoryview(archive_bytes)
            while view:
                written = os.write(file_fd, view)
                if written <= 0:
                    raise OSError("unable to write complete test package")
                view = view[written:]
            os.fsync(file_fd)
            os.close(file_fd)
            file_fd = None

            # Serialize publishers for this digest directory. Without this
            # lock, a writer can replace a valid inode while another writer or
            # reader still holds it open; its link count then drops to zero and
            # the integrity reader correctly rejects that transient state.
            fcntl.flock(directory_fd, fcntl.LOCK_EX)
            try:
                # A content-addressed object is immutable once published.
                # Never replace an existing valid object: this also ensures
                # readers cannot observe its link count change during a read.
                try:
                    existing = self._read_file_at(directory_fd, final_name)
                except FileNotFoundError:
                    pass
                else:
                    if not hmac.compare_digest(hashlib.sha256(existing).hexdigest(), digest):
                        raise ValueError("existing content-addressed object failed integrity check")
                    return _storage_key(digest)

                # Publish the fully written, digest-verified temporary file
                # atomically. Readers see either no object or the complete one.
                os.replace(
                    temporary_name,
                    final_name,
                    src_dir_fd=directory_fd,
                    dst_dir_fd=directory_fd,
                )
                os.fsync(directory_fd)
            finally:
                fcntl.flock(directory_fd, fcntl.LOCK_UN)
        finally:
            if file_fd is not None:
                os.close(file_fd)
            try:
                os.unlink(temporary_name, dir_fd=directory_fd)
            except FileNotFoundError:
                pass
            os.close(directory_fd)

        return _storage_key(digest)

    def get(self, storage_key: str, *, expected_sha256: str) -> bytes:
        """Read a package by its canonical key and verify its content digest."""
        digest = _validate_digest(expected_sha256)
        if storage_key != _storage_key(digest):
            raise ValueError("storage key does not match the expected content digest")
        directory_fd = self._open_digest_directory(digest)
        try:
            content = self._read_file_at(directory_fd, f"{digest}.zip")
        finally:
            os.close(directory_fd)
        actual = hashlib.sha256(content).hexdigest()
        if not hmac.compare_digest(actual, digest):
            raise ValueError("stored test package SHA-256 digest does not match")
        return content
