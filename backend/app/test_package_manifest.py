"""Strict validation for immutable, version-bound judge test-package archives.

This module validates package bytes and metadata only. It does not publish problems,
access object storage, extract files to disk, or execute student-submitted programs.
"""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import stat
import zipfile
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any
from uuid import UUID

MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_EXPANDED_BYTES = 256 * 1024 * 1024
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_ARCHIVE_FILES = 2_000
MAX_TEST_CASES = 1_000
MAX_COMPRESSION_RATIO = 100


@dataclass(frozen=True, slots=True)
class TestCaseFile:
    index: int
    input_path: str
    answer_path: str
    score: int


@dataclass(frozen=True, slots=True)
class TestPackageManifest:
    schema_version: int
    problem_version_id: UUID
    tests: tuple[TestCaseFile, ...]


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("manifest contains a duplicate JSON key")
        result[key] = value
    return result


def _safe_archive_path(value: Any) -> str:
    if not isinstance(value, str) or not value or len(value) > 240:
        raise ValueError("manifest file path is invalid")
    if "\x00" in value or "\\" in value or value.startswith("/"):
        raise ValueError("manifest file path must be a relative POSIX path")
    path = PurePosixPath(value)
    if any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError("manifest file path contains an unsafe component")
    if path.as_posix() != value:
        raise ValueError("manifest file path is not normalized")
    return value


def _parse_manifest(raw: bytes, expected_problem_version_id: UUID) -> TestPackageManifest:
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ValueError("manifest exceeds the size limit")
    try:
        data = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=lambda _value: (_ for _ in ()).throw(
                ValueError("manifest contains a non-finite number")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest must be valid UTF-8 JSON") from exc

    if not isinstance(data, dict) or set(data) != {
        "schema_version",
        "problem_version_id",
        "tests",
    }:
        raise ValueError("manifest has an unsupported shape")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported test-package manifest version")
    try:
        version_id = UUID(data["problem_version_id"])
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("manifest problem version identifier is invalid") from exc
    if version_id != expected_problem_version_id:
        raise ValueError("test package belongs to a different problem version")

    raw_tests = data["tests"]
    if not isinstance(raw_tests, list) or not 1 <= len(raw_tests) <= MAX_TEST_CASES:
        raise ValueError("manifest test count is outside the allowed range")

    tests: list[TestCaseFile] = []
    used_paths: set[str] = set()
    total_score = 0
    for expected_index, item in enumerate(raw_tests, start=1):
        if not isinstance(item, dict) or set(item) != {
            "index",
            "input",
            "answer",
            "score",
        }:
            raise ValueError("test case has an unsupported shape")
        if type(item["index"]) is not int or item["index"] != expected_index:
            raise ValueError("test indexes must be unique and sequential from 1")
        if type(item["score"]) is not int or not 0 <= item["score"] <= 1_000_000:
            raise ValueError("test score is outside the allowed range")
        input_path = _safe_archive_path(item["input"])
        answer_path = _safe_archive_path(item["answer"])
        if input_path == answer_path:
            raise ValueError("input and answer paths must be different")
        for path in (input_path, answer_path):
            folded = path.casefold()
            if folded in used_paths or folded == "manifest.json":
                raise ValueError("manifest contains duplicate or reserved file paths")
            used_paths.add(folded)
        total_score += item["score"]
        if total_score > 1_000_000:
            raise ValueError("total test score exceeds the allowed range")
        tests.append(
            TestCaseFile(
                index=expected_index,
                input_path=input_path,
                answer_path=answer_path,
                score=item["score"],
            )
        )
    return TestPackageManifest(
        schema_version=1,
        problem_version_id=version_id,
        tests=tuple(tests),
    )


def validate_test_package_archive(
    archive_bytes: bytes,
    *,
    expected_sha256: str,
    expected_problem_version_id: UUID,
) -> TestPackageManifest:
    """Validate digest, ZIP structure, manifest binding and referenced files.

    No archive member is extracted to the filesystem. The caller must persist the
    returned verification result only after this function succeeds.
    """
    if not isinstance(archive_bytes, bytes) or not archive_bytes:
        raise ValueError("test package must be non-empty bytes")
    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
        raise ValueError("test package archive exceeds the size limit")
    if (
        not isinstance(expected_sha256, str)
        or len(expected_sha256) != 64
        or any(char not in "0123456789abcdef" for char in expected_sha256)
    ):
        raise ValueError("expected SHA-256 digest must be 64 lowercase hexadecimal characters")
    actual_digest = hashlib.sha256(archive_bytes).hexdigest()
    if not hmac.compare_digest(actual_digest, expected_sha256):
        raise ValueError("test package SHA-256 digest does not match")

    try:
        archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError("test package is not a valid ZIP archive") from exc

    with archive:
        entries = archive.infolist()
        if not entries or len(entries) > MAX_ARCHIVE_FILES:
            raise ValueError("test package file count is outside the allowed range")

        by_name: dict[str, zipfile.ZipInfo] = {}
        total_expanded = 0
        for entry in entries:
            name = entry.filename
            if not name or "\x00" in name or "\\" in name or name.startswith("/"):
                raise ValueError("archive contains an unsafe path")
            path = PurePosixPath(name.rstrip("/") if entry.is_dir() else name)
            if not path.parts or any(part in {"", ".", ".."} for part in path.parts):
                raise ValueError("archive contains a path traversal component")
            normalized = path.as_posix()
            if normalized != name.rstrip("/"):
                raise ValueError("archive contains a non-normalized path")
            folded = normalized.casefold()
            if folded in by_name:
                raise ValueError("archive contains duplicate normalized paths")

            mode = entry.external_attr >> 16
            file_type = stat.S_IFMT(mode)
            if file_type not in {0, stat.S_IFREG, stat.S_IFDIR}:
                raise ValueError("archive contains a link or special file")
            if entry.flag_bits & 0x1:
                raise ValueError("encrypted archive members are not supported")
            if entry.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}:
                raise ValueError("archive uses an unsupported compression method")
            if entry.file_size < 0 or entry.file_size > MAX_FILE_BYTES:
                raise ValueError("archive member exceeds the per-file size limit")
            if not entry.is_dir():
                ratio = entry.file_size / max(entry.compress_size, 1)
                if ratio > MAX_COMPRESSION_RATIO:
                    raise ValueError("archive member exceeds the compression-ratio limit")
                total_expanded += entry.file_size
            if total_expanded > MAX_EXPANDED_BYTES:
                raise ValueError("expanded test package exceeds the size limit")
            by_name[folded] = entry

        manifest_entry = by_name.get("manifest.json")
        if manifest_entry is None or manifest_entry.is_dir():
            raise ValueError("test package must contain a root manifest.json")
        try:
            with archive.open(manifest_entry) as stream:
                manifest_bytes = stream.read(MAX_MANIFEST_BYTES + 1)
        except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
            raise ValueError("test package manifest could not be read") from exc
        manifest = _parse_manifest(manifest_bytes, expected_problem_version_id)

        expected_files = {"manifest.json"}
        for test in manifest.tests:
            expected_files.add(test.input_path.casefold())
            expected_files.add(test.answer_path.casefold())
        actual_files = {
            name for name, entry in by_name.items() if not entry.is_dir()
        }
        if actual_files != expected_files:
            raise ValueError("archive files do not exactly match the manifest")

        for test in manifest.tests:
            for member_name in (test.input_path, test.answer_path):
                entry = by_name[member_name.casefold()]
                if entry.is_dir() or entry.file_size == 0:
                    raise ValueError("test input and answer files must be non-empty regular files")
                try:
                    with archive.open(entry) as stream:
                        remaining = entry.file_size
                        while remaining:
                            chunk = stream.read(min(64 * 1024, remaining))
                            if not chunk:
                                raise ValueError("archive member ended before its declared size")
                            remaining -= len(chunk)
                        if stream.read(1):
                            raise ValueError("archive member exceeds its declared size")
                except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                    raise ValueError("test package member could not be read") from exc

    return manifest
