"""Evidence-based student learning summaries from completed judge results."""

from collections import Counter
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import require_roles
from app.curriculum_catalog import get_knowledge_point
from app.db import get_db
from app.domain_models import LessonProgress, MistakeRecord, Problem, ProblemVersion, Submission
from app.lesson_content import list_lessons
from app.models import User

router = APIRouter(prefix="/api/v1/learning", tags=["learning"])

_TERMINAL_STUDENT_VERDICTS = {
    "accepted",
    "wrong_answer",
    "time_limit_exceeded",
    "memory_limit_exceeded",
    "runtime_error",
    "compile_error",
}
_FAILURE_VERDICTS = _TERMINAL_STUDENT_VERDICTS - {"accepted"}
_ANALYSIS_LIMIT = 500
_RECENT_FAILURE_LIMIT = 10


class KnowledgePointProgress(BaseModel):
    id: str
    title: str
    domain: str
    difficulty: int
    summary: str
    attempts: int
    accepted_attempts: int
    failed_attempts: int
    failure_rate: float
    error_types: dict[str, int]
    review_signal: str
    latest_attempt_at: datetime


class RecentLearningFailure(BaseModel):
    submission_id: UUID
    problem_slug: str
    problem_title: str
    status: str
    score: int
    created_at: datetime
    knowledge_points: list[str]


class MistakeRecordResponse(BaseModel):
    id: UUID
    submission_id: UUID
    problem_slug: str
    problem_title: str
    verdict: str
    score: int
    submission_created_at: datetime
    review_status: Literal["needs_review", "reviewing", "mastered", "dismissed"]
    note: str
    next_review_at: datetime | None
    last_reviewed_at: datetime | None
    created_at: datetime
    updated_at: datetime
    knowledge_points: list[str]


class MistakeReviewSummary(BaseModel):
    total_count: int
    needs_review_count: int
    reviewing_count: int
    mastered_count: int
    dismissed_count: int
    due_count: int
    overdue_count: int
    unscheduled_count: int


class MistakeRecordUpdateRequest(BaseModel):
    review_status: Literal["needs_review", "reviewing", "mastered", "dismissed"] | None = None
    note: str | None = Field(default=None, max_length=2000)
    next_review_at: datetime | None = None

    @field_validator("next_review_at")
    @classmethod
    def validate_next_review_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("next_review_at must include a timezone.")
        return value


class LearningProfile(BaseModel):
    total_submission_count: int
    total_lesson_count: int
    completed_lesson_count: int
    lesson_completion_rate: float
    analyzed_submission_count: int
    pending_submission_count: int
    system_error_count: int
    analysis_limit_reached: bool
    knowledge_points: list[KnowledgePointProgress]
    recent_failures: list[RecentLearningFailure]


@router.get("/profile", response_model=LearningProfile)
def read_learning_profile(
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
) -> LearningProfile:
    """Summarize only the authenticated student's own completed, student-visible verdicts."""
    # Queue/system counts describe the student's complete history, not only the
    # bounded 500-row sample used for knowledge-point analysis. The grouped
    # counts also provide the total, avoiding a separate full-history count.
    status_counts = dict(
        db.execute(
            select(Submission.status, func.count())
            .where(Submission.user_id == actor.id)
            .group_by(Submission.status)
        ).all()
    )
    total_count = sum(status_counts.values())
    terminal_count = sum(status_counts.get(verdict, 0) for verdict in _TERMINAL_STUDENT_VERDICTS)
    pending_count = sum(
        count
        for verdict, count in status_counts.items()
        if verdict not in _TERMINAL_STUDENT_VERDICTS and verdict != "system_error"
    )
    system_error_count = status_counts.get("system_error", 0)

    # Select only fields needed for the summary. Loading Submission ORM objects
    # would also hydrate source_code for every row, although this endpoint never
    # displays or analyzes source text.
    rows = db.execute(
        select(
            Submission.id,
            Submission.status,
            Submission.score,
            Submission.created_at,
            ProblemVersion.knowledge_point_ids,
            Problem.slug,
            Problem.title,
        )
        .join(ProblemVersion, Submission.problem_version_id == ProblemVersion.id)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
        .where(
            Submission.user_id == actor.id,
            Submission.status.in_(_TERMINAL_STUDENT_VERDICTS),
        )
        .order_by(Submission.created_at.desc(), Submission.id.desc())
        .limit(_ANALYSIS_LIMIT)
    ).all()

    aggregates: dict[str, dict] = {}
    recent_failures: list[RecentLearningFailure] = []
    analyzed_count = 0
    point_cache: dict[str, dict | None] = {}

    for (
        submission_id,
        status,
        score,
        created_at,
        knowledge_point_ids,
        problem_slug,
        problem_title,
    ) in rows:
        if status == "system_error":
            continue
        if status not in _TERMINAL_STUDENT_VERDICTS:
            continue

        analyzed_count += 1
        point_ids = list(
            dict.fromkeys(
                point_id for point_id in (knowledge_point_ids or []) if isinstance(point_id, str)
            )
        )
        point_titles: list[str] = []
        for point_id in point_ids:
            if point_id not in point_cache:
                point_cache[point_id] = get_knowledge_point(point_id)
            point = point_cache[point_id]
            if point is None:
                continue
            point_titles.append(point["title"])
            aggregate = aggregates.setdefault(
                point_id,
                {
                    "point": point,
                    "attempts": 0,
                    "accepted_attempts": 0,
                    "failed_attempts": 0,
                    "error_types": Counter(),
                    "latest_attempt_at": created_at,
                },
            )
            aggregate["attempts"] += 1
            if status == "accepted":
                aggregate["accepted_attempts"] += 1
            else:
                aggregate["failed_attempts"] += 1
                aggregate["error_types"][status] += 1
            aggregate["latest_attempt_at"] = max(aggregate["latest_attempt_at"], created_at)

        if status in _FAILURE_VERDICTS and len(recent_failures) < _RECENT_FAILURE_LIMIT:
            recent_failures.append(
                RecentLearningFailure(
                    submission_id=submission_id,
                    problem_slug=problem_slug,
                    problem_title=problem_title,
                    status=status,
                    score=score,
                    created_at=created_at,
                    knowledge_points=point_titles,
                )
            )

    progress: list[KnowledgePointProgress] = []
    for point_id, aggregate in aggregates.items():
        attempts = aggregate["attempts"]
        failures = aggregate["failed_attempts"]
        failure_rate = failures / attempts if attempts else 0.0
        if attempts < 3:
            review_signal = "insufficient_data"
        elif failure_rate >= 0.5:
            review_signal = "needs_review"
        else:
            review_signal = "steady"
        point = aggregate["point"]
        progress.append(
            KnowledgePointProgress(
                id=point_id,
                title=point["title"],
                domain=point["domain"],
                difficulty=point["difficulty"],
                summary=point["summary"],
                attempts=attempts,
                accepted_attempts=aggregate["accepted_attempts"],
                failed_attempts=failures,
                failure_rate=round(failure_rate, 4),
                error_types=dict(aggregate["error_types"]),
                review_signal=review_signal,
                latest_attempt_at=aggregate["latest_attempt_at"],
            )
        )

    progress.sort(
        key=lambda item: (
            item.review_signal != "needs_review",
            -item.failure_rate,
            -item.attempts,
            item.title,
        )
    )
    lesson_catalog = list_lessons(None)
    lesson_ids = [lesson["id"] for lesson in lesson_catalog]
    completed_lesson_count = (
        db.scalar(
            select(func.count(LessonProgress.id)).where(
                LessonProgress.user_id == actor.id,
                LessonProgress.lesson_id.in_(lesson_ids),
            )
        )
        or 0
    )
    total_lesson_count = len(lesson_ids)

    return LearningProfile(
        total_submission_count=total_count,
        total_lesson_count=total_lesson_count,
        completed_lesson_count=completed_lesson_count,
        lesson_completion_rate=(
            round(completed_lesson_count / total_lesson_count, 4) if total_lesson_count else 0.0
        ),
        analyzed_submission_count=analyzed_count,
        pending_submission_count=pending_count,
        system_error_count=system_error_count,
        analysis_limit_reached=terminal_count > _ANALYSIS_LIMIT,
        knowledge_points=progress,
        recent_failures=recent_failures,
    )


def _mistake_select():
    """Select review metadata only; never hydrate a submission source snapshot."""
    return (
        select(
            MistakeRecord.id,
            MistakeRecord.submission_id,
            MistakeRecord.review_status,
            MistakeRecord.note,
            MistakeRecord.next_review_at,
            MistakeRecord.last_reviewed_at,
            MistakeRecord.created_at,
            MistakeRecord.updated_at,
            Submission.status,
            Submission.score,
            Submission.created_at.label("submission_created_at"),
            Problem.slug,
            Problem.title,
            ProblemVersion.knowledge_point_ids,
        )
        .join(Submission, MistakeRecord.submission_id == Submission.id)
        .join(ProblemVersion, Submission.problem_version_id == ProblemVersion.id)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
    )


def _mistake_response(row) -> MistakeRecordResponse:
    point_titles: list[str] = []
    for point_id in dict.fromkeys(row.knowledge_point_ids or []):
        if not isinstance(point_id, str):
            continue
        point = get_knowledge_point(point_id)
        if point is not None:
            point_titles.append(point["title"])
    return MistakeRecordResponse(
        id=row.id,
        submission_id=row.submission_id,
        problem_slug=row.slug,
        problem_title=row.title,
        verdict=row.status,
        score=row.score,
        submission_created_at=row.submission_created_at,
        review_status=row.review_status,
        note=row.note,
        next_review_at=row.next_review_at,
        last_reviewed_at=row.last_reviewed_at,
        created_at=row.created_at,
        updated_at=row.updated_at,
        knowledge_points=point_titles,
    )


@router.get("/mistakes/summary", response_model=MistakeReviewSummary)
def read_mistake_review_summary(
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
) -> MistakeReviewSummary:
    """Return aggregate review counts for the authenticated student's own archive."""
    now = datetime.now(UTC)
    active_status = MistakeRecord.review_status.in_(("needs_review", "reviewing"))
    row = db.execute(
        select(
            func.count(MistakeRecord.id).label("total_count"),
            func.sum(case((MistakeRecord.review_status == "needs_review", 1), else_=0)).label(
                "needs_review_count"
            ),
            func.sum(case((MistakeRecord.review_status == "reviewing", 1), else_=0)).label(
                "reviewing_count"
            ),
            func.sum(case((MistakeRecord.review_status == "mastered", 1), else_=0)).label(
                "mastered_count"
            ),
            func.sum(case((MistakeRecord.review_status == "dismissed", 1), else_=0)).label(
                "dismissed_count"
            ),
            func.sum(
                case(
                    (
                        active_status
                        & MistakeRecord.next_review_at.is_not(None)
                        & (MistakeRecord.next_review_at <= now),
                        1,
                    ),
                    else_=0,
                )
            ).label("due_count"),
            func.sum(
                case(
                    (active_status & (MistakeRecord.next_review_at < now), 1),
                    else_=0,
                )
            ).label("overdue_count"),
            func.sum(
                case(
                    (active_status & MistakeRecord.next_review_at.is_(None), 1),
                    else_=0,
                )
            ).label("unscheduled_count"),
        ).where(MistakeRecord.user_id == actor.id)
    ).one()
    return MistakeReviewSummary(
        total_count=int(row.total_count or 0),
        needs_review_count=int(row.needs_review_count or 0),
        reviewing_count=int(row.reviewing_count or 0),
        mastered_count=int(row.mastered_count or 0),
        dismissed_count=int(row.dismissed_count or 0),
        due_count=int(row.due_count or 0),
        overdue_count=int(row.overdue_count or 0),
        unscheduled_count=int(row.unscheduled_count or 0),
    )


@router.get("/mistakes", response_model=list[MistakeRecordResponse])
def list_mistake_records(
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
    review_status: Annotated[
        Literal["needs_review", "reviewing", "mastered", "dismissed"] | None,
        Query(),
    ] = None,
    submission_id: UUID | None = None,
    due_only: bool = False,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[MistakeRecordResponse]:
    query = _mistake_select().where(MistakeRecord.user_id == actor.id)
    if review_status is not None:
        query = query.where(MistakeRecord.review_status == review_status)
    if submission_id is not None:
        query = query.where(MistakeRecord.submission_id == submission_id)
    if due_only:
        now = datetime.now(UTC)
        query = query.where(
            MistakeRecord.review_status.in_(("needs_review", "reviewing")),
            MistakeRecord.next_review_at.is_not(None),
            MistakeRecord.next_review_at <= now,
        )
        ordering = (MistakeRecord.next_review_at.asc(), MistakeRecord.id.asc())
    else:
        ordering = (MistakeRecord.updated_at.desc(), MistakeRecord.id.desc())
    rows = db.execute(query.order_by(*ordering).offset(offset).limit(limit)).all()
    return [_mistake_response(row) for row in rows]


@router.put("/mistakes/{submission_id}", response_model=MistakeRecordResponse)
def save_mistake_record(
    submission_id: UUID,
    request: Request,
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
) -> MistakeRecordResponse:
    _require_origin_and_csrf(request)
    submission = db.execute(
        select(Submission.id, Submission.status).where(
            Submission.id == submission_id,
            Submission.user_id == actor.id,
        )
    ).one_or_none()
    if submission is None:
        raise HTTPException(status_code=404, detail="Submission not found.")
    if submission.status not in _FAILURE_VERDICTS:
        raise HTTPException(
            status_code=409,
            detail="Only completed student-error submissions can be added to the mistake archive.",
        )

    record = db.scalar(
        select(MistakeRecord).where(
            MistakeRecord.user_id == actor.id,
            MistakeRecord.submission_id == submission_id,
        )
    )
    if record is None:
        record = MistakeRecord(user_id=actor.id, submission_id=submission_id)
        db.add(record)
        try:
            db.commit()
        except IntegrityError:
            # Concurrent idempotent saves may race on the unique constraint.
            db.rollback()
            record = db.scalar(
                select(MistakeRecord).where(
                    MistakeRecord.user_id == actor.id,
                    MistakeRecord.submission_id == submission_id,
                )
            )
            if record is None:
                raise
    row = db.execute(
        _mistake_select().where(
            MistakeRecord.user_id == actor.id,
            MistakeRecord.submission_id == submission_id,
        )
    ).one()
    return _mistake_response(row)


@router.patch("/mistakes/{mistake_id}", response_model=MistakeRecordResponse)
def update_mistake_record(
    mistake_id: UUID,
    request: Request,
    payload: MistakeRecordUpdateRequest,
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
) -> MistakeRecordResponse:
    _require_origin_and_csrf(request)
    if not payload.model_fields_set:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    record = db.scalar(
        select(MistakeRecord).where(
            MistakeRecord.id == mistake_id,
            MistakeRecord.user_id == actor.id,
        )
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Mistake record not found.")
    if "review_status" in payload.model_fields_set and payload.review_status is not None:
        record.review_status = payload.review_status
        if payload.review_status in {"reviewing", "mastered"}:
            record.last_reviewed_at = datetime.now(UTC)
    if "note" in payload.model_fields_set:
        record.note = payload.note or ""
    if "next_review_at" in payload.model_fields_set:
        record.next_review_at = payload.next_review_at
    record.updated_at = datetime.now(UTC)
    db.commit()
    row = db.execute(
        _mistake_select().where(
            MistakeRecord.id == mistake_id,
            MistakeRecord.user_id == actor.id,
        )
    ).one()
    return _mistake_response(row)


@router.delete("/mistakes/{mistake_id}", status_code=204)
def delete_mistake_record(
    mistake_id: UUID,
    request: Request,
    actor: Annotated[User, Depends(require_roles("student"))],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    _require_origin_and_csrf(request)
    record = db.scalar(
        select(MistakeRecord).where(
            MistakeRecord.id == mistake_id,
            MistakeRecord.user_id == actor.id,
        )
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Mistake record not found.")
    db.delete(record)
    db.commit()
