import hashlib
import io
import json
import zipfile
from uuid import uuid4

import pytest

from app.test_package_service import load_verified_test_package


class MemoryStorage:
    def __init__(self, payload: bytes):
        self.payload = payload
        self.requested_key = None
        self.requested_digest = None

    def get(self, storage_key: str, *, expected_sha256: str) -> bytes:
        self.requested_key = storage_key
        self.requested_digest = expected_sha256
        return self.payload


def make_package(version_id):
    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version_id),
        "tests": [
            {"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}
        ],
    }
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest).encode())
        archive.writestr("tests/1.in", b"1 2\n")
        archive.writestr("tests/1.out", b"3\n")
    return output.getvalue()


def test_service_returns_only_a_version_bound_verified_package():
    version_id = uuid4()
    payload = make_package(version_id)
    checksum = hashlib.sha256(payload).hexdigest()
    storage = MemoryStorage(payload)

    result = load_verified_test_package(
        storage,
        storage_key=f"sha256/{checksum[:2]}/{checksum}.zip",
        expected_sha256=checksum,
        expected_problem_version_id=version_id,
    )

    assert result.archive_bytes == payload
    assert result.manifest.problem_version_id == version_id
    assert result.manifest.tests[0].score == 100
    assert storage.requested_digest == checksum


def test_service_rejects_package_bound_to_another_problem_version():
    payload = make_package(uuid4())
    checksum = hashlib.sha256(payload).hexdigest()

    with pytest.raises(ValueError, match="different problem version"):
        load_verified_test_package(
            MemoryStorage(payload),
            storage_key="opaque-key",
            expected_sha256=checksum,
            expected_problem_version_id=uuid4(),
        )


def test_service_rejects_storage_bytes_with_wrong_digest():
    payload = make_package(uuid4())

    with pytest.raises(ValueError, match="digest does not match"):
        load_verified_test_package(
            MemoryStorage(payload),
            storage_key="opaque-key",
            expected_sha256="0" * 64,
            expected_problem_version_id=uuid4(),
        )
