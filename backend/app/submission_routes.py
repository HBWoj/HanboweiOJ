"""Student code submission APIs with a transactional judge outbox.

The API stores source snapshots and durable queue records only. It never compiles or
executes submitted code; a separately reviewed isolated Runner is still required.
"""

from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field, field_validator
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth_routes import (
    _positive_int,
    _redis_client,
    _require_origin_and_csrf,
    _required_secret,
)
from app.authorization import get_authenticated_user, require_roles
from app.db import get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    Contest,
    ContestParticipant,
    ContestProblem,
    JudgeJob,
    Problem,
    ProblemVersion,
    Submission,
    SubmissionTestResult,
)
from app.models import User
from app.rate_limits import consume_submission_rate_limit

router = APIRouter(prefix="/api/v1/submissions", tags=["submissions"])


class SubmissionCreateRequest(BaseModel):
    problem_version_id: UUID
    source_code: str = Field(min_length=1, max_length=65_536)
    language: Literal["cpp17"] = "cpp17"
    assignment_id: UUID | None = None
    contest_id: UUID | None = None

    @field_validator("source_code")
    @classmethod
    def validate_source_code_utf8_size(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 65_536:
            raise ValueError("Source code must not exceed 65536 UTF-8 bytes.")
        return value


class SubmissionReceipt(BaseModel):
    id: UUID
    status: str
    created_at: datetime


class SubmissionListItem(BaseModel):
    id: UUID
    user_id: UUID
    problem_version_id: UUID
    assignment_id: UUID | None
    contest_id: UUID | None
    language: str
    status: str
    score: int
    time_used_ms: int | None
    memory_used_kb: int | None
    created_at: datetime
    judged_at: datetime | None


class TestResultSummary(BaseModel):
    test_index: int
    status: str
    score: int
    time_used_ms: int | None
    memory_used_kb: int | None
    public_message: str | None


class SubmissionDetail(SubmissionListItem):
    source_code: str
    public_message: str | None
    test_results: list[TestResultSummary]


def _now() -> datetime:
    return datetime.now(UTC)


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value


def _teacher_can_view(db: Session, submission: Submission, teacher_id: UUID) -> bool:
    if submission.assignment_id is not None:
        owned_assignment = db.scalar(
            select(Assignment.id)
            .join(Classroom, Assignment.classroom_id == Classroom.id)
            .where(
                Assignment.id == submission.assignment_id,
                Classroom.teacher_id == teacher_id,
            )
        )
        if owned_assignment is not None:
            return True
    if submission.contest_id is not None:
        owned_contest = db.scalar(
            select(Contest.id).where(
                Contest.id == submission.contest_id,
                Contest.created_by == teacher_id,
            )
        )
        if owned_contest is not None:
            return True
    return False


def _can_view(db: Session, submission: Submission, actor: User) -> bool:
    if actor.role == "admin":
        return True
    if actor.role == "student":
        return submission.user_id == actor.id
    return _teacher_can_view(db, submission, actor.id)


def _list_item(submission: Submission) -> SubmissionListItem:
    return SubmissionListItem(
        id=submission.id,
        user_id=submission.user_id,
        problem_version_id=submission.problem_version_id,
        assignment_id=submission.assignment_id,
        contest_id=submission.contest_id,
        language=submission.language,
        status=submission.status,
        score=submission.score,
        time_used_ms=submission.time_used_ms,
        memory_used_kb=submission.memory_used_kb,
        created_at=submission.created_at,
        judged_at=submission.judged_at,
    )


@router.post("", response_model=SubmissionReceipt, status_code=status.HTTP_202_ACCEPTED)
def create_submission(
    payload: SubmissionCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    redis_client: Annotated[Redis, Depends(_redis_client)],
    actor: Annotated[User, Depends(require_roles("student"))],
) -> SubmissionReceipt:
    _require_origin_and_csrf(request)
    if payload.assignment_id is not None and payload.contest_id is not None:
        raise HTTPException(
            status_code=422, detail="A submission cannot target both an assignment and a contest."
        )
    if not payload.source_code.strip():
        raise HTTPException(status_code=422, detail="Source code cannot be blank.")
    if "\x00" in payload.source_code:
        raise HTTPException(status_code=422, detail="Source code cannot contain NUL bytes.")

    try:
        rate_limit = consume_submission_rate_limit(
            redis_client,
            secret=_required_secret("RATE_LIMIT_SECRET"),
            user_id=str(actor.id),
            per_user_limit=_positive_int("SUBMISSION_USER_LIMIT", 10),
            window_seconds=_positive_int("SUBMISSION_RATE_WINDOW_SECONDS", 60),
        )
    except RedisError as exc:
        raise HTTPException(
            status_code=503, detail="Submission service is temporarily unavailable."
        ) from exc
    if not rate_limit.allowed:
        raise HTTPException(
            status_code=429,
            detail="Submission rate limit exceeded. Please wait before submitting again.",
            headers={"Retry-After": str(rate_limit.retry_after_seconds)},
        )

    version = db.get(ProblemVersion, payload.problem_version_id)
    if version is None or version.status != "published":
        raise HTTPException(status_code=404, detail="Problem version not found.")
    problem = db.get(Problem, version.problem_id)
    if problem is None or problem.status != "published":
        raise HTTPException(status_code=404, detail="Problem version not found.")

    current_time = _now()
    if payload.assignment_id is not None:
        assignment = db.get(Assignment, payload.assignment_id)
        if (
            assignment is None
            or assignment.status != "published"
            or assignment.problem_version_id != version.id
        ):
            raise HTTPException(status_code=404, detail="Assignment not found.")
        if assignment.available_at is not None and _aware(assignment.available_at) > current_time:
            raise HTTPException(status_code=409, detail="Assignment is not available yet.")
        if assignment.due_at is not None and _aware(assignment.due_at) < current_time:
            raise HTTPException(status_code=409, detail="Assignment deadline has passed.")
        membership = db.scalar(
            select(ClassroomMembership.id)
            .join(Classroom, ClassroomMembership.classroom_id == Classroom.id)
            .where(
                ClassroomMembership.classroom_id == assignment.classroom_id,
                ClassroomMembership.student_id == actor.id,
                ClassroomMembership.status == "active",
                Classroom.status == "active",
            )
        )
        if membership is None:
            raise HTTPException(status_code=404, detail="Assignment not found.")

    if payload.contest_id is not None:
        contest = db.get(Contest, payload.contest_id)
        if contest is None or contest.status not in {"scheduled", "running"}:
            raise HTTPException(status_code=404, detail="Contest not found.")
        if not (_aware(contest.starts_at) <= current_time < _aware(contest.ends_at)):
            raise HTTPException(status_code=409, detail="Contest is not accepting submissions.")
        participant = db.scalar(
            select(ContestParticipant.id).where(
                ContestParticipant.contest_id == contest.id,
                ContestParticipant.user_id == actor.id,
                ContestParticipant.status == "registered",
            )
        )
        if participant is None:
            raise HTTPException(status_code=404, detail="Contest not found.")
        contest_problem = db.scalar(
            select(ContestProblem.id).where(
                ContestProblem.contest_id == contest.id,
                ContestProblem.problem_version_id == version.id,
            )
        )
        if contest_problem is None:
            raise HTTPException(status_code=404, detail="Contest problem not found.")

    submission = Submission(
        user_id=actor.id,
        problem_version_id=version.id,
        assignment_id=payload.assignment_id,
        contest_id=payload.contest_id,
        language=payload.language,
        source_code=payload.source_code,
        status="queued",
        # Use the same server-received timestamp as the contest/assignment
        # eligibility check. A slow commit must not move an accepted attempt
        # past the contest end boundary in leaderboard queries.
        created_at=current_time,
    )
    db.add(submission)
    db.flush()
    db.add(JudgeJob(submission_id=submission.id, status="pending", attempts=0))
    db.commit()
    db.refresh(submission)
    return SubmissionReceipt(
        id=submission.id,
        status=submission.status,
        created_at=submission.created_at,
    )


@router.get("", response_model=list[SubmissionListItem])
def list_submissions(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(default=50, ge=1, le=100),
) -> list[SubmissionListItem]:
    # The list response contains metadata only. Selecting ORM entities here would
    # also load each full source_code snapshot for every row in the page.
    query = select(
        Submission.id,
        Submission.user_id,
        Submission.problem_version_id,
        Submission.assignment_id,
        Submission.contest_id,
        Submission.language,
        Submission.status,
        Submission.score,
        Submission.time_used_ms,
        Submission.memory_used_kb,
        Submission.created_at,
        Submission.judged_at,
    )
    if actor.role == "student":
        query = query.where(Submission.user_id == actor.id)
    elif actor.role == "teacher":
        query = (
            query.outerjoin(Assignment, Submission.assignment_id == Assignment.id)
            .outerjoin(Classroom, Assignment.classroom_id == Classroom.id)
            .outerjoin(Contest, Submission.contest_id == Contest.id)
            .where(
                or_(
                    Classroom.teacher_id == actor.id,
                    Contest.created_by == actor.id,
                )
            )
        )
    rows = db.execute(query.order_by(Submission.created_at.desc()).limit(limit)).all()
    return [SubmissionListItem(**row._mapping) for row in rows]


@router.get("/{submission_id}", response_model=SubmissionDetail)
def read_submission(
    submission_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SubmissionDetail:
    submission = db.get(Submission, submission_id)
    if submission is None or not _can_view(db, submission, actor):
        raise HTTPException(status_code=404, detail="Submission not found.")
    test_results = db.scalars(
        select(SubmissionTestResult)
        .where(SubmissionTestResult.submission_id == submission.id)
        .order_by(SubmissionTestResult.test_index)
    ).all()
    return SubmissionDetail(
        **_list_item(submission).model_dump(),
        source_code=submission.source_code,
        public_message=submission.public_message,
        test_results=[
            TestResultSummary(
                test_index=item.test_index,
                status=item.status,
                score=item.score,
                time_used_ms=item.time_used_ms,
                memory_used_kb=item.memory_used_kb,
                public_message=item.public_message,
            )
            for item in test_results
        ],
    )
