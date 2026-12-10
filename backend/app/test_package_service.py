"""Trusted read path for version-bound test packages.

This service composes private storage retrieval with strict archive validation. It does
not change database state or publish a problem; callers must apply authorization and
review policy separately.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.test_package_manifest import TestPackageManifest, validate_test_package_archive


class TestPackageStorage(Protocol):
    def get(self, storage_key: str, *, expected_sha256: str) -> bytes: ...


@dataclass(frozen=True, slots=True)
class VerifiedTestPackage:
    storage_key: str
    sha256: str
    manifest: TestPackageManifest
    archive_bytes: bytes


def load_verified_test_package(
    storage: TestPackageStorage,
    *,
    storage_key: str,
    expected_sha256: str,
    expected_problem_version_id: UUID,
) -> VerifiedTestPackage:
    """Retrieve and validate a package before any downstream judge use."""
    archive_bytes = storage.get(storage_key, expected_sha256=expected_sha256)
    manifest = validate_test_package_archive(
        archive_bytes,
        expected_sha256=expected_sha256,
        expected_problem_version_id=expected_problem_version_id,
    )
    return VerifiedTestPackage(
        storage_key=storage_key,
        sha256=expected_sha256,
        manifest=manifest,
        archive_bytes=archive_bytes,
    )
