"""Evidence-based student learning summaries from completed judge results."""

from collections import Counter
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.authorization import require_roles
from app.curriculum_catalog import get_knowledge_point
from app.db import get_db
from app.domain_models import Problem, ProblemVersion, Submission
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


class LearningProfile(BaseModel):
    total_submission_count: int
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
    terminal_count = sum(
        status_counts.get(verdict, 0) for verdict in _TERMINAL_STUDENT_VERDICTS
    )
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
    return LearningProfile(
        total_submission_count=total_count,
        analyzed_submission_count=analyzed_count,
        pending_submission_count=pending_count,
        system_error_count=system_error_count,
        analysis_limit_reached=terminal_count > _ANALYSIS_LIMIT,
        knowledge_points=progress,
        recent_failures=recent_failures,
    )
