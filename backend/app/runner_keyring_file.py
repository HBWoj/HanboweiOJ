"""Permission-checked, bounded file loading and atomic in-process keyring swaps.

This is a reusable deployment primitive, not a secret manager or a production
HTTP gateway. The host/orchestrator remains responsible for provisioning files.
"""

from __future__ import annotations

import os
import stat
import threading

from app.runner_keyring import RunnerKeyring

_MAX_KEYRING_FILE_BYTES = 16 * 1024


def load_runner_keyring_file(
    path: str | os.PathLike[str],
    *,
    expected_owner_uid: int | None = None,
) -> RunnerKeyring:
    """Load a keyring from a bounded regular file without following symlinks.

    On POSIX, group/world permission bits are rejected. The caller may pin the
    expected file owner UID. File contents are never included in raised errors.
    """
    if expected_owner_uid is not None and (
        isinstance(expected_owner_uid, bool)
        or not isinstance(expected_owner_uid, int)
        or expected_owner_uid < 0
    ):
        raise ValueError("Runner keyring expected owner UID is invalid")
    if not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("Runner keyring loading requires O_NOFOLLOW support")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | os.O_NOFOLLOW

    try:
        fd = os.open(os.fspath(path), flags)
    except OSError as exc:
        raise ValueError("Runner keyring file cannot be opened safely") from exc

    try:
        metadata = os.fstat(fd)
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("Runner keyring path must be a regular file")
        if metadata.st_size < 1 or metadata.st_size > _MAX_KEYRING_FILE_BYTES:
            raise ValueError("Runner keyring file size is invalid")
        if os.name == "posix":
            if stat.S_IMODE(metadata.st_mode) & 0o077:
                raise ValueError("Runner keyring file permissions are too broad")
            if expected_owner_uid is not None and metadata.st_uid != expected_owner_uid:
                raise ValueError("Runner keyring file owner is invalid")
        elif expected_owner_uid is not None:
            raise ValueError("Owner UID checks are supported only on POSIX")

        chunks: list[bytes] = []
        remaining = _MAX_KEYRING_FILE_BYTES + 1
        while remaining:
            chunk = os.read(fd, min(remaining, 4096))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        raw = b"".join(chunks)
        if len(raw) > _MAX_KEYRING_FILE_BYTES:
            raise ValueError("Runner keyring file exceeds the 16 KiB limit")
    finally:
        os.close(fd)

    try:
        encoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Runner keyring file must be UTF-8") from exc
    return RunnerKeyring.from_json(encoded)


class RunnerKeyringProvider:
    """Thread-safe reference to the active immutable keyring.

    Reload validates a complete replacement before swapping it. A failed reload
    leaves the previous keyring untouched; callers can choose to stop accepting
    traffic when reload errors occur.
    """

    def __init__(self, keyring: RunnerKeyring) -> None:
        if not isinstance(keyring, RunnerKeyring):
            raise TypeError("Runner keyring is required")
        self._lock = threading.Lock()
        self._keyring = keyring

    def snapshot(self) -> RunnerKeyring:
        with self._lock:
            return self._keyring

    def reload_file(
        self,
        path: str | os.PathLike[str],
        *,
        expected_owner_uid: int | None = None,
    ) -> tuple[str, ...]:
        replacement = load_runner_keyring_file(
            path,
            expected_owner_uid=expected_owner_uid,
        )
        with self._lock:
            self._keyring = replacement
        return replacement.key_ids
