"""Problem authoring and read-only catalog endpoints.

Publishing is intentionally not exposed yet: it must be gated by a real test-package
integrity verifier and independent review, not by a client-supplied status flag.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.curriculum_catalog import get_knowledge_point
from app.db import get_db
from app.domain_models import Problem, ProblemVersion
from app.models import User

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
    memory_limit_mb: int = Field(default=256, ge=16, le=1_048_576)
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
    memory_limit_mb: int = Field(default=256, ge=16, le=1_048_576)
    knowledge_point_ids: list[str] = Field(default_factory=list, max_length=100)
    tags: list[str] = Field(default_factory=list, max_length=30)
    difficulty: str | None = Field(default=None, max_length=32)
    source_license: str = Field(default="original", min_length=1, max_length=200)


class ProblemSummary(BaseModel):
    id: UUID
    slug: str
    title: str
    status: str
    latest_version: int | None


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
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Knowledge point identifiers must not contain duplicates.",
        )
    unknown_ids = [
        point_id for point_id in point_ids if get_knowledge_point(point_id) is None
    ]
    if unknown_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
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

    results: list[ProblemSummary] = []
    for problem in db.scalars(query):
        published_only = actor.role == "student" or (
            actor.role == "teacher" and problem.owner_id != actor.id
        )
        version = _latest_version(db, problem.id, published_only=published_only)
        results.append(
            ProblemSummary(
                id=problem.id,
                slug=problem.slug,
                title=problem.title,
                status=problem.status,
                latest_version=version.version if version else None,
            )
        )
    return results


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
        version_id=version.id,
        statement_md=version.statement_md,
        input_format=version.input_format,
        output_format=version.output_format,
        constraints_text=version.constraints_text,
        samples=version.samples,
        time_limit_ms=version.time_limit_ms,
        memory_limit_mb=version.memory_limit_mb,
        knowledge_point_ids=version.knowledge_point_ids,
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
    )
