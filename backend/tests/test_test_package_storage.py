import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.test_package_storage import FilesystemTestPackageStorage


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_storage_round_trip_uses_canonical_content_addressed_key(tmp_path):
    storage = FilesystemTestPackageStorage(tmp_path / "private")
    payload = b"test package bytes"
    checksum = digest(payload)

    key = storage.put(payload, expected_sha256=checksum)

    assert key == f"sha256/{checksum[:2]}/{checksum}.zip"
    assert storage.get(key, expected_sha256=checksum) == payload
    stored = tmp_path / "private" / "sha256" / checksum[:2] / f"{checksum}.zip"
    assert stored.stat().st_mode & 0o777 == 0o600
    assert (tmp_path / "private").stat().st_mode & 0o777 == 0o700
    assert (tmp_path / "private" / "sha256").stat().st_mode & 0o777 == 0o700
    assert (tmp_path / "private" / "sha256" / checksum[:2]).stat().st_mode & 0o777 == 0o700


def test_put_rejects_digest_mismatch(tmp_path):
    storage = FilesystemTestPackageStorage(tmp_path / "private")
    with pytest.raises(ValueError, match="digest does not match"):
        storage.put(b"payload", expected_sha256="0" * 64)


def test_get_rejects_noncanonical_or_untrusted_key(tmp_path):
    storage = FilesystemTestPackageStorage(tmp_path / "private")
    payload = b"payload"
    checksum = digest(payload)
    key = storage.put(payload, expected_sha256=checksum)

    with pytest.raises(ValueError, match="storage key"):
        storage.get(f"../../{key}", expected_sha256=checksum)


def test_get_detects_modified_storage_object(tmp_path):
    storage_root = tmp_path / "private"
    storage = FilesystemTestPackageStorage(storage_root)
    payload = b"original"
    checksum = digest(payload)
    key = storage.put(payload, expected_sha256=checksum)
    object_path = storage_root / "sha256" / checksum[:2] / f"{checksum}.zip"
    object_path.write_bytes(b"tampered")

    with pytest.raises(ValueError, match="digest does not match"):
        storage.get(key, expected_sha256=checksum)


def test_put_is_idempotent_for_same_content(tmp_path):
    storage = FilesystemTestPackageStorage(tmp_path / "private")
    payload = b"same immutable object"
    checksum = digest(payload)

    first = storage.put(payload, expected_sha256=checksum)
    second = storage.put(payload, expected_sha256=checksum)

    assert first == second
    assert storage.get(first, expected_sha256=checksum) == payload


@pytest.mark.skipif(not hasattr(os, "symlink"), reason="symlinks are unavailable")
def test_get_refuses_symlinked_object(tmp_path):
    storage_root = tmp_path / "private"
    storage = FilesystemTestPackageStorage(storage_root)
    payload = b"package"
    checksum = digest(payload)
    key = storage.put(payload, expected_sha256=checksum)
    object_path = storage_root / "sha256" / checksum[:2] / f"{checksum}.zip"
    replacement = tmp_path / "outside.zip"
    replacement.write_bytes(payload)
    object_path.unlink()
    object_path.symlink_to(replacement)

    with pytest.raises(OSError):
        storage.get(key, expected_sha256=checksum)


def test_read_only_storage_reads_without_changing_permissions(tmp_path):
    storage_root = tmp_path / "private"
    writable = FilesystemTestPackageStorage(storage_root)
    payload = b"read-only worker package"
    checksum = digest(payload)
    key = writable.put(payload, expected_sha256=checksum)

    (storage_root / "sha256" / checksum[:2]).chmod(0o500)
    (storage_root / "sha256").chmod(0o500)
    storage_root.chmod(0o500)
    object_path = storage_root / "sha256" / checksum[:2] / f"{checksum}.zip"
    object_path.chmod(0o400)

    readonly = FilesystemTestPackageStorage(storage_root, read_only=True)
    assert readonly.get(key, expected_sha256=checksum) == payload
    assert storage_root.stat().st_mode & 0o777 == 0o500
    assert (storage_root / "sha256").stat().st_mode & 0o777 == 0o500
    assert (storage_root / "sha256" / checksum[:2]).stat().st_mode & 0o777 == 0o500
    with pytest.raises(PermissionError, match="read-only"):
        readonly.put(payload, expected_sha256=checksum)


def test_read_only_storage_requires_existing_root(tmp_path):
    with pytest.raises(FileNotFoundError, match="root does not exist"):
        FilesystemTestPackageStorage(tmp_path / "missing", read_only=True)


def test_concurrent_puts_publish_one_readable_immutable_object(tmp_path):
    storage = FilesystemTestPackageStorage(tmp_path / "private")
    payload = b"concurrent content-addressed package" * 100
    checksum = digest(payload)

    with ThreadPoolExecutor(max_workers=8) as executor:
        keys = list(
            executor.map(
                lambda _index: storage.put(payload, expected_sha256=checksum),
                range(32),
            )
        )

    assert set(keys) == {f"sha256/{checksum[:2]}/{checksum}.zip"}
    assert storage.get(keys[0], expected_sha256=checksum) == payload
    stored = tmp_path / "private" / "sha256" / checksum[:2] / f"{checksum}.zip"
    assert stored.stat().st_nlink == 1


def test_put_rejects_tampered_existing_content_addressed_object(tmp_path):
    storage_root = tmp_path / "private"
    storage = FilesystemTestPackageStorage(storage_root)
    payload = b"expected immutable package"
    checksum = digest(payload)
    key = storage.put(payload, expected_sha256=checksum)
    object_path = storage_root / "sha256" / checksum[:2] / f"{checksum}.zip"
    object_path.write_bytes(b"tampered")

    with pytest.raises(ValueError, match="existing content-addressed object"):
        storage.put(payload, expected_sha256=checksum)

    with pytest.raises(ValueError, match="digest does not match"):
        storage.get(key, expected_sha256=checksum)
