"""Problem authoring and read-only catalog endpoints.

Publishing is intentionally not exposed yet: it must be gated by a real test-package
integrity verifier and independent review, not by a client-supplied status flag.
"""

import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.curriculum_catalog import get_knowledge_point
from app.db import get_db
from app.domain_models import (
    MAX_PROBLEM_MEMORY_LIMIT_MB,
    Problem,
    ProblemVersion,
    TestPackage,
    TestPackageReview,
)
from app.models import User
from app.test_package_manifest import validate_test_package_archive
from app.test_package_storage import FilesystemTestPackageStorage

router = APIRouter(prefix="/api/v1/problems", tags=["problems"])


class SamplePair(BaseModel):
    input: str = Field(max_length=20_000)
    output: str = Field(max_length=20_000)


class ProblemCreateRequest(BaseModel):
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1, max_length=200)
    statement_md: str = Field(min_length=1, max_length=100_000)
    input_format: str = Field(min_length=1, max_length=20_000)
    output_format: str = Field(min_length=1, max_length=20_000)
    constraints_text: str = Field(min_length=1, max_length=20_000)
    samples: list[SamplePair] = Field(min_length=1, max_length=20)
    time_limit_ms: int = Field(default=1000, ge=100, le=60_000)
    memory_limit_mb: int = Field(default=256, ge=16, le=MAX_PROBLEM_MEMORY_LIMIT_MB)
    knowledge_point_ids: list[Annotated[str, Field(max_length=100)]] = Field(
        default_factory=list, max_length=100
    )
    tags: list[Annotated[str, Field(max_length=50)]] = Field(default_factory=list, max_length=30)
    difficulty: str | None = Field(default=None, max_length=32)
    source_license: str = Field(default="original", min_length=1, max_length=200)


class ProblemVersionCreateRequest(BaseModel):
    statement_md: str = Field(min_length=1, max_length=100_000)
    input_format: str = Field(min_length=1, max_length=20_000)
    output_format: str = Field(min_length=1, max_length=20_000)
    constraints_text: str = Field(min_length=1, max_length=20_000)
    samples: list[SamplePair] = Field(min_length=1, max_length=20)
    time_limit_ms: int = Field(default=1000, ge=100, le=60_000)
    memory_limit_mb: int = Field(default=256, ge=16, le=MAX_PROBLEM_MEMORY_LIMIT_MB)
    knowledge_point_ids: list[str] = Field(default_factory=list, max_length=100)
    tags: list[str] = Field(default_factory=list, max_length=30)
    difficulty: str | None = Field(default=None, max_length=32)
    source_license: str = Field(default="original", min_length=1, max_length=200)


class TestPackageReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    notes: str = Field(default="", max_length=4_000)


class TestPackageResponse(BaseModel):
    id: UUID
    problem_version_id: UUID
    sha256: str
    status: str
    review_status: str
    test_count: int


class TestPackageReviewResponse(BaseModel):
    id: UUID
    test_package_id: UUID
    reviewer_id: UUID
    decision: str
    created_at: datetime


class ProblemVersionWorkflowResponse(BaseModel):
    problem_id: UUID
    version_id: UUID
    problem_status: str
    version_status: str


class ProblemSummary(BaseModel):
    id: UUID
    slug: str
    title: str
    status: str
    latest_version: int | None
    latest_version_status: str | None = None
    test_package_status: str | None = None
    test_package_review_status: str | None = None
    knowledge_point_ids: list[str] = Field(default_factory=list)


class ProblemDetail(ProblemSummary):
    version_id: UUID
    statement_md: str
    input_format: str
    output_format: str
    constraints_text: str
    samples: list[dict]
    time_limit_ms: int
    memory_limit_mb: int
    knowledge_point_ids: list[str]
    tags: list[str]
    difficulty: str | None


def _validated_knowledge_point_ids(point_ids: list[str]) -> list[str]:
    """Reject unknown or duplicate syllabus identifiers before persisting problem metadata."""
    if len(point_ids) != len(set(point_ids)):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Knowledge point identifiers must not contain duplicates.",
        )
    unknown_ids = [point_id for point_id in point_ids if get_knowledge_point(point_id) is None]
    if unknown_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Unknown knowledge point identifiers: {', '.join(unknown_ids)}",
        )
    return point_ids


def _latest_version(db: Session, problem_id: UUID, published_only: bool) -> ProblemVersion | None:
    query = select(ProblemVersion).where(ProblemVersion.problem_id == problem_id)
    if published_only:
        query = query.where(ProblemVersion.status == "published")
    return db.scalar(query.order_by(desc(ProblemVersion.version)).limit(1))


@router.post(
    "",
    response_model=ProblemSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_problem(
    payload: ProblemCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ProblemSummary:
    _require_origin_and_csrf(request)
    knowledge_point_ids = _validated_knowledge_point_ids(payload.knowledge_point_ids)
    problem = Problem(
        slug=payload.slug,
        title=payload.title,
        owner_id=actor.id,
        status="draft",
    )
    db.add(problem)
    try:
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md=payload.statement_md,
            input_format=payload.input_format,
            output_format=payload.output_format,
            constraints_text=payload.constraints_text,
            samples=[sample.model_dump() for sample in payload.samples],
            time_limit_ms=payload.time_limit_ms,
            memory_limit_mb=payload.memory_limit_mb,
            knowledge_point_ids=knowledge_point_ids,
            tags=payload.tags,
            difficulty=payload.difficulty,
            source_license=payload.source_license,
            status="draft",
        )
        db.add(version)
        db.commit()
        db.refresh(problem)
        return ProblemSummary(
            id=problem.id,
            slug=problem.slug,
            title=problem.title,
            status=problem.status,
            latest_version=version.version,
            knowledge_point_ids=knowledge_point_ids,
        )
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A problem with this slug already exists.",
        ) from exc
    except Exception:
        db.rollback()
        raise


@router.get("", response_model=list[ProblemSummary])
def list_problems(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ProblemSummary]:
    query = select(Problem).order_by(Problem.slug)
    if actor.role == "admin":
        pass
    elif actor.role == "teacher":
        query = query.where((Problem.status == "published") | (Problem.owner_id == actor.id))
    else:
        query = query.where(Problem.status == "published")

    problems = list(db.scalars(query))
    if not problems:
        return []

    # Rank only versions visible to this actor, then return the latest visible
    # version and its knowledge-point mapping in one query (no N+1 lookups).
    ranked_versions = select(
        ProblemVersion.problem_id.label("problem_id"),
        ProblemVersion.id.label("version_id"),
        ProblemVersion.version.label("version"),
        ProblemVersion.status.label("version_status"),
        ProblemVersion.knowledge_point_ids.label("knowledge_point_ids"),
        func.row_number()
        .over(
            partition_by=ProblemVersion.problem_id,
            order_by=ProblemVersion.version.desc(),
        )
        .label("version_rank"),
    ).join(Problem, Problem.id == ProblemVersion.problem_id)
    if actor.role == "student":
        ranked_versions = ranked_versions.where(
            Problem.status == "published",
            ProblemVersion.status == "published",
        )
    elif actor.role == "teacher":
        ranked_versions = ranked_versions.where(
            or_(
                Problem.owner_id == actor.id,
                ProblemVersion.status == "published",
            )
        )

    visible_versions = ranked_versions.subquery()
    latest_versions = {
        row[0]: (row[1], row[2], row[3], row[4], row[5] or [])
        for row in db.execute(
            select(
                visible_versions.c.problem_id,
                visible_versions.c.version,
                visible_versions.c.version_status,
                TestPackage.status,
                TestPackage.review_status,
                visible_versions.c.knowledge_point_ids,
            )
            .outerjoin(TestPackage, TestPackage.problem_version_id == visible_versions.c.version_id)
            .where(visible_versions.c.version_rank == 1)
        ).all()
    }
    return [
        ProblemSummary(
            id=problem.id,
            slug=problem.slug,
            title=problem.title,
            status=problem.status,
            latest_version=(
                latest_versions[problem.id][0] if problem.id in latest_versions else None
            ),
            latest_version_status=(
                latest_versions[problem.id][1]
                if problem.id in latest_versions and actor.role != "student"
                else None
            ),
            test_package_status=(
                latest_versions[problem.id][2]
                if problem.id in latest_versions and actor.role != "student"
                else None
            ),
            test_package_review_status=(
                latest_versions[problem.id][3]
                if problem.id in latest_versions and actor.role != "student"
                else None
            ),
            knowledge_point_ids=(
                latest_versions[problem.id][4] if problem.id in latest_versions else []
            ),
        )
        for problem in problems
    ]


@router.get("/{slug}", response_model=ProblemDetail)
def read_problem(
    slug: str,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ProblemDetail:
    problem = db.scalar(select(Problem).where(Problem.slug == slug))
    if problem is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")
    can_read_draft = actor.role == "admin" or (
        actor.role == "teacher" and problem.owner_id == actor.id
    )
    if problem.status != "published" and not can_read_draft:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")

    version = _latest_version(
        db,
        problem.id,
        published_only=not can_read_draft,
    )
    if version is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No readable problem version is available.",
        )
    return ProblemDetail(
        id=problem.id,
        slug=problem.slug,
        title=problem.title,
        status=problem.status,
        latest_version=version.version,
        knowledge_point_ids=version.knowledge_point_ids or [],
        version_id=version.id,
        statement_md=version.statement_md,
        input_format=version.input_format,
        output_format=version.output_format,
        constraints_text=version.constraints_text,
        samples=version.samples,
        time_limit_ms=version.time_limit_ms,
        memory_limit_mb=version.memory_limit_mb,
        tags=version.tags,
        difficulty=version.difficulty,
    )


@router.post(
    "/{slug}/versions",
    response_model=ProblemSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_problem_version(
    slug: str,
    payload: ProblemVersionCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ProblemSummary:
    """Create a new draft revision without changing the currently published version."""
    _require_origin_and_csrf(request)
    knowledge_point_ids = _validated_knowledge_point_ids(payload.knowledge_point_ids)
    problem = db.scalar(select(Problem).where(Problem.slug == slug))
    if problem is None or (actor.role != "admin" and problem.owner_id != actor.id):
        raise HTTPException(status_code=404, detail="Problem not found.")
    if problem.status == "archived":
        raise HTTPException(status_code=409, detail="Archived problems cannot be revised.")

    latest = _latest_version(db, problem.id, published_only=False)
    next_version = 1 if latest is None else latest.version + 1
    version = ProblemVersion(
        problem_id=problem.id,
        version=next_version,
        statement_md=payload.statement_md,
        input_format=payload.input_format,
        output_format=payload.output_format,
        constraints_text=payload.constraints_text,
        samples=[sample.model_dump() for sample in payload.samples],
        time_limit_ms=payload.time_limit_ms,
        memory_limit_mb=payload.memory_limit_mb,
        knowledge_point_ids=knowledge_point_ids,
        tags=payload.tags,
        difficulty=payload.difficulty,
        source_license=payload.source_license,
        status="draft",
    )
    db.add(version)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A concurrent revision was created; reload and try again.",
        ) from exc
    return ProblemSummary(
        id=problem.id,
        slug=problem.slug,
        title=problem.title,
        status=problem.status,
        latest_version=version.version,
        knowledge_point_ids=knowledge_point_ids,
    )


def _test_package_storage() -> FilesystemTestPackageStorage:
    root = os.environ.get("TEST_PACKAGE_STORAGE_ROOT")
    if not root:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Private test-package storage is not configured.",
        )
    try:
        return FilesystemTestPackageStorage(Path(root))
    except (OSError, RuntimeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Private test-package storage is unavailable.",
        ) from exc


@router.put(
    "/{slug}/versions/{version_id}/test-package",
    response_model=TestPackageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_test_package(
    slug: str,
    version_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    sha256: Annotated[str, Header(alias="X-Content-SHA256")],
) -> TestPackageResponse:
    """Store and validate a version-bound ZIP package; independent review remains required."""
    _require_origin_and_csrf(request)
    problem = db.scalar(select(Problem).where(Problem.slug == slug))
    if problem is None or (actor.role != "admin" and problem.owner_id != actor.id):
        raise HTTPException(status_code=404, detail="Problem not found.")
    version = db.get(ProblemVersion, version_id)
    if version is None or version.problem_id != problem.id:
        raise HTTPException(status_code=404, detail="Problem version not found.")
    if problem.status == "archived" or version.status in {"published", "archived"}:
        raise HTTPException(
            status_code=409, detail="Archived or published versions cannot be changed."
        )
    existing = db.scalar(select(TestPackage).where(TestPackage.problem_version_id == version.id))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A test package already exists for this problem version.",
        )

    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type not in {"application/zip", "application/octet-stream"}:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Test packages must be uploaded as a ZIP archive.",
        )
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > 64 * 1024 * 1024:
                raise HTTPException(status_code=413, detail="Test package exceeds 64 MiB.")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid Content-Length header.") from exc

    chunks: list[bytes] = []
    total_size = 0
    async for chunk in request.stream():
        total_size += len(chunk)
        if total_size > 64 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Test package exceeds 64 MiB.")
        chunks.append(chunk)
    archive_bytes = b"".join(chunks)

    try:
        manifest = validate_test_package_archive(
            archive_bytes,
            expected_sha256=sha256,
            expected_problem_version_id=version.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    storage = _test_package_storage()
    try:
        storage_key = storage.put(archive_bytes, expected_sha256=sha256)
    except (OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Test package could not be stored safely.",
        ) from exc

    # Re-check and lock the owning records after archive validation/storage.
    # Review, publication and upload all acquire locks in problem -> version -> package
    # order so a concurrent state transition cannot attach a package to a published
    # version or publish while its package is being replaced/reviewed.
    locked_problem = db.scalar(
        select(Problem)
        .where(Problem.id == problem.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    locked_version = db.scalar(
        select(ProblemVersion)
        .where(ProblemVersion.id == version.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if (
        locked_problem is None
        or locked_version is None
        or locked_version.problem_id != locked_problem.id
        or (actor.role != "admin" and locked_problem.owner_id != actor.id)
    ):
        raise HTTPException(status_code=404, detail="Problem version not found.")
    if locked_problem.status == "archived" or locked_version.status in {
        "published",
        "archived",
    }:
        raise HTTPException(
            status_code=409, detail="Archived or published versions cannot be changed."
        )
    existing = db.scalar(
        select(TestPackage)
        .where(TestPackage.problem_version_id == locked_version.id)
        .with_for_update()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A test package already exists for this problem version.",
        )

    package = TestPackage(
        problem_version_id=locked_version.id,
        storage_key=storage_key,
        sha256=sha256,
        manifest={
            "schema_version": manifest.schema_version,
            "test_count": len(manifest.tests),
            "total_score": sum(test.score for test in manifest.tests),
        },
        status="verified",
        review_status="pending",
        verified_at=datetime.now(UTC),
    )
    db.add(package)
    try:
        db.commit()
        db.refresh(package)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A test package was concurrently attached to this problem version.",
        ) from exc
    return TestPackageResponse(
        id=package.id,
        problem_version_id=package.problem_version_id,
        sha256=package.sha256,
        status=package.status,
        review_status=package.review_status,
        test_count=len(manifest.tests),
    )


@router.post(
    "/{slug}/versions/{version_id}/test-package/reviews",
    response_model=TestPackageReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def review_test_package(
    slug: str,
    version_id: UUID,
    payload: TestPackageReviewRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> TestPackageReviewResponse:
    """Record an independent review; authors cannot approve their own test package."""
    _require_origin_and_csrf(request)
    problem = db.scalar(
        select(Problem)
        .where(Problem.slug == slug)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found.")
    version = db.scalar(
        select(ProblemVersion)
        .where(ProblemVersion.id == version_id, ProblemVersion.problem_id == problem.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if version is None:
        raise HTTPException(status_code=404, detail="Problem version not found.")
    if version.status in {"published", "archived"} or problem.status == "archived":
        raise HTTPException(
            status_code=409, detail="Published or archived versions cannot be reviewed."
        )
    if problem.owner_id is None:
        raise HTTPException(status_code=409, detail="Problem author identity is unavailable.")
    if problem.owner_id == actor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Problem authors cannot review their own test packages.",
        )
    package = db.scalar(
        select(TestPackage).where(TestPackage.problem_version_id == version.id).with_for_update()
    )
    if package is None or package.status != "verified":
        raise HTTPException(status_code=409, detail="A verified test package is required.")
    review = TestPackageReview(
        test_package_id=package.id,
        reviewer_id=actor.id,
        decision=payload.decision,
        notes=payload.notes.strip(),
    )
    package.review_status = payload.decision
    db.add(review)
    db.commit()
    db.refresh(review)
    return TestPackageReviewResponse(
        id=review.id,
        test_package_id=review.test_package_id,
        reviewer_id=review.reviewer_id,
        decision=review.decision,
        created_at=review.created_at,
    )


@router.post(
    "/{slug}/versions/{version_id}/submit-review",
    response_model=ProblemVersionWorkflowResponse,
)
def submit_problem_version_for_review(
    slug: str,
    version_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ProblemVersionWorkflowResponse:
    """Submit a draft version only after its test package has independent approval."""
    _require_origin_and_csrf(request)
    problem = db.scalar(
        select(Problem)
        .where(Problem.slug == slug)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if problem is None or (actor.role != "admin" and problem.owner_id != actor.id):
        raise HTTPException(status_code=404, detail="Problem not found.")
    version = db.scalar(
        select(ProblemVersion)
        .where(ProblemVersion.id == version_id, ProblemVersion.problem_id == problem.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if version is None:
        raise HTTPException(status_code=404, detail="Problem version not found.")
    if version.status != "draft":
        raise HTTPException(status_code=409, detail="Only draft versions can enter review.")

    package = db.scalar(
        select(TestPackage)
        .where(TestPackage.problem_version_id == version.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if package is None or package.status != "verified" or package.review_status != "approved":
        raise HTTPException(
            status_code=409,
            detail="A verified and independently approved test package is required.",
        )
    if problem.owner_id is None:
        raise HTTPException(status_code=409, detail="Problem author identity is unavailable.")
    approved_review_id = db.scalar(
        select(TestPackageReview.id)
        .where(
            TestPackageReview.test_package_id == package.id,
            TestPackageReview.decision == "approved",
            TestPackageReview.reviewer_id != problem.owner_id,
        )
        .limit(1)
    )
    if approved_review_id is None:
        raise HTTPException(
            status_code=409,
            detail="An independent test-package approval record is required.",
        )

    version.status = "review"
    if problem.status != "published":
        problem.status = "review"
    db.commit()
    return ProblemVersionWorkflowResponse(
        problem_id=problem.id,
        version_id=version.id,
        problem_status=problem.status,
        version_status=version.status,
    )


@router.post(
    "/{slug}/versions/{version_id}/publish",
    response_model=ProblemVersionWorkflowResponse,
)
def publish_problem_version(
    slug: str,
    version_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin"))],
) -> ProblemVersionWorkflowResponse:
    """Publish a reviewed version only after an independent test-package approval."""
    _require_origin_and_csrf(request)
    if os.getenv("ALLOW_PROBLEM_PUBLICATION", "false").strip().lower() not in {
        "1",
        "true",
        "yes",
    }:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Problem publication is disabled until the isolated Runner passes release gates.",
        )
    problem = db.scalar(
        select(Problem)
        .where(Problem.slug == slug)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found.")
    version = db.scalar(
        select(ProblemVersion)
        .where(ProblemVersion.id == version_id, ProblemVersion.problem_id == problem.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if version is None:
        raise HTTPException(status_code=404, detail="Problem version not found.")
    if version.status != "review":
        raise HTTPException(status_code=409, detail="Only reviewed versions can be published.")

    package = db.scalar(
        select(TestPackage)
        .where(TestPackage.problem_version_id == version.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if package is None or package.status != "verified" or package.review_status != "approved":
        raise HTTPException(
            status_code=409,
            detail="A verified and approved test package is required before publication.",
        )
    if problem.owner_id is None:
        raise HTTPException(status_code=409, detail="Problem author identity is unavailable.")
    approved_review_id = db.scalar(
        select(TestPackageReview.id)
        .where(
            TestPackageReview.test_package_id == package.id,
            TestPackageReview.decision == "approved",
            TestPackageReview.reviewer_id != problem.owner_id,
        )
        .limit(1)
    )
    if approved_review_id is None:
        raise HTTPException(
            status_code=409,
            detail="An independent test-package approval record is required.",
        )

    version.status = "published"
    problem.status = "published"
    db.commit()
    return ProblemVersionWorkflowResponse(
        problem_id=problem.id,
        version_id=version.id,
        problem_status=problem.status,
        version_status=version.status,
    )
