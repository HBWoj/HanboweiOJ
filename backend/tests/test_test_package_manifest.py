import hashlib
import io
import json
import zipfile
from uuid import uuid4

import pytest

from app.test_package_manifest import validate_test_package_archive


def make_archive(version_id=None, *, tests=None, extra_files=None):
    version_id = version_id or uuid4()
    tests = tests or [
        {"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}
    ]
    manifest = {
        "schema_version": 1,
        "problem_version_id": str(version_id),
        "tests": tests,
    }
    files = {
        "manifest.json": json.dumps(manifest).encode(),
        "tests/1.in": b"1 2\n",
        "tests/1.out": b"3\n",
    }
    files.update(extra_files or {})
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return output.getvalue(), version_id


def validate(archive, version_id):
    return validate_test_package_archive(
        archive,
        expected_sha256=hashlib.sha256(archive).hexdigest(),
        expected_problem_version_id=version_id,
    )


def test_valid_archive_is_bound_to_exact_problem_version():
    archive, version_id = make_archive()
    manifest = validate(archive, version_id)
    assert manifest.problem_version_id == version_id
    assert len(manifest.tests) == 1
    assert manifest.tests[0].score == 100


def test_digest_mismatch_is_rejected():
    archive, version_id = make_archive()
    with pytest.raises(ValueError, match="SHA-256"):
        validate_test_package_archive(
            archive,
            expected_sha256="0" * 64,
            expected_problem_version_id=version_id,
        )


def test_package_for_another_version_is_rejected():
    archive, _version_id = make_archive()
    with pytest.raises(ValueError, match="different problem version"):
        validate(archive, uuid4())


def test_duplicate_manifest_json_keys_are_rejected():
    version_id = uuid4()
    raw_manifest = (
        '{"schema_version":1,"schema_version":1,'
        f'"problem_version_id":"{version_id}",'
        '"tests":[{"index":1,"input":"tests/1.in",'
        '"answer":"tests/1.out","score":100}]}'
    ).encode()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("manifest.json", raw_manifest)
        archive.writestr("tests/1.in", b"1")
        archive.writestr("tests/1.out", b"1")
    with pytest.raises(ValueError, match="duplicate JSON key"):
        validate(output.getvalue(), version_id)


@pytest.mark.parametrize("unsafe_path", ["../escape.in", "/absolute.in", "tests\\escape.in"])
def test_unsafe_manifest_paths_are_rejected(unsafe_path):
    archive, version_id = make_archive(
        tests=[{"index": 1, "input": unsafe_path, "answer": "tests/1.out", "score": 100}]
    )
    with pytest.raises(ValueError):
        validate(archive, version_id)


def test_archive_with_unreferenced_file_is_rejected():
    archive, version_id = make_archive(extra_files={"tests/extra.txt": b"unexpected"})
    with pytest.raises(ValueError, match="exactly match"):
        validate(archive, version_id)


def test_duplicate_archive_paths_are_rejected():
    version_id = uuid4()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("manifest.json", b"{}")
        archive.writestr("tests/1.in", b"1")
        archive.writestr("TESTS/1.IN", b"1")
    with pytest.raises(ValueError, match="duplicate normalized paths"):
        validate(output.getvalue(), version_id)


def test_archive_symlink_is_rejected():
    version_id = uuid4()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        info = zipfile.ZipInfo("link")
        info.external_attr = (0o120777 << 16)
        archive.writestr(info, "target")
    with pytest.raises(ValueError, match="link or special"):
        validate(output.getvalue(), version_id)


def test_non_sequential_or_boolean_test_index_is_rejected():
    for index in (2, True):
        archive, version_id = make_archive(
            tests=[{"index": index, "input": "tests/1.in", "answer": "tests/1.out", "score": 100}]
        )
        with pytest.raises(ValueError, match="sequential"):
            validate(archive, version_id)


def test_duplicate_or_case_colliding_test_paths_are_rejected():
    archive, version_id = make_archive(
        tests=[
            {"index": 1, "input": "tests/1.in", "answer": "tests/1.out", "score": 50},
            {"index": 2, "input": "TESTS/1.IN", "answer": "tests/2.out", "score": 50},
        ],
        extra_files={"tests/2.out": b"2"},
    )
    with pytest.raises(ValueError, match="duplicate or reserved"):
        validate(archive, version_id)


def test_empty_test_files_are_rejected():
    archive, version_id = make_archive(extra_files={"tests/1.in": b""})
    with pytest.raises(ValueError, match="non-empty"):
        validate(archive, version_id)
