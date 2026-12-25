"""Contest creation, registration and deterministic live/final standings APIs."""

import csv
import io
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import and_, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.contest_scoring import (
    CURRENT_CONTEST_SCORING_VERSION,
    SUPPORTED_CONTEST_SCORING_VERSIONS,
    ScoringSubmission,
    calculate_acm_standings,
    calculate_custom_standings,
    calculate_oi_standings,
)
from app.db import get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    Contest,
    ContestParticipant,
    ContestProblem,
    ContestStatus,
    Problem,
    ProblemVersion,
    Submission,
)
from app.models import User

router = APIRouter(prefix="/api/v1/contests", tags=["contests"])


def _contestant_alias(contest_id: UUID, user_id: UUID) -> str:
    """Return a stable pseudonym scoped to one contest, not a cross-contest identifier."""
    digest = sha256(f"{contest_id}:{user_id}".encode("ascii")).hexdigest()[:12]
    return f"选手-{digest}"


_TERMINAL_SUBMISSION_STATUSES = (
    "accepted",
    "wrong_answer",
    "time_limit_exceeded",
    "memory_limit_exceeded",
    "runtime_error",
    "compile_error",
    "system_error",
)


class ContestCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=20_000)
    mode: Literal["oi", "acm", "custom"] = "oi"
    starts_at: datetime
    ends_at: datetime
    penalty_minutes: int = Field(default=20, ge=0, le=1440)
    freeze_minutes: int = Field(default=0, ge=0, le=1440)
    is_public: bool = False
    scoring_config: dict = Field(default_factory=dict)


class ContestParticipantCreateRequest(BaseModel):
    student_id: UUID


class ContestDisqualificationRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class ContestClassroomInviteRequest(BaseModel):
    classroom_id: UUID


class ContestClassroomInviteSummary(BaseModel):
    classroom_id: UUID
    invited_count: int
    already_registered_count: int
    disqualified_count: int


class ContestParticipantSummary(BaseModel):
    user_id: UUID
    display_name: str
    username: str
    status: str
    registered_at: datetime
    disqualified_by: UUID | None = None
    disqualified_by_name: str | None = None
    disqualified_at: datetime | None = None
    disqualification_reason: str | None = None


class ContestProblemCreateRequest(BaseModel):
    problem_version_id: UUID
    display_order: int = Field(ge=1, le=500)
    label: str = Field(min_length=1, max_length=8)
    max_score: int = Field(default=100, ge=1, le=1_000_000)
    partial_score_enabled: bool = True


class ContestSummary(BaseModel):
    id: UUID
    created_by: UUID
    title: str
    description: str
    mode: str
    scoring_version: str
    status: str
    starts_at: datetime
    ends_at: datetime
    is_public: bool


class ContestProblemSummary(BaseModel):
    id: UUID
    problem_version_id: UUID
    display_order: int
    label: str
    max_score: int
    partial_score_enabled: bool


class ContestProblemDetail(ContestProblemSummary):
    slug: str
    title: str
    statement_md: str
    input_format: str
    output_format: str
    constraints_text: str
    samples: list[dict]
    time_limit_ms: int
    memory_limit_mb: int


class ProblemStandingResponse(BaseModel):
    contest_problem_id: UUID
    label: str
    score: int
    max_score: int
    solved: bool
    attempts: int
    penalty_seconds: int


class StandingResponse(BaseModel):
    rank: int
    display_name: str
    total_score: int
    solved_count: int
    penalty_seconds: int
    problem_scores: list[ProblemStandingResponse]


def _now() -> datetime:
    return datetime.now(UTC)


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value


def _effective_status(contest: Contest, now: datetime) -> str:
    if contest.status in {
        ContestStatus.DRAFT.value,
        ContestStatus.CANCELLED.value,
        ContestStatus.ENDED.value,
    }:
        return contest.status
    starts_at = _aware(contest.starts_at)
    ends_at = _aware(contest.ends_at)
    if now >= ends_at:
        return ContestStatus.ENDED.value
    if now >= starts_at:
        return ContestStatus.RUNNING.value
    return ContestStatus.SCHEDULED.value


def _owned_contest(
    db: Session,
    contest_id: UUID,
    actor: User,
    *,
    for_update: bool = False,
) -> Contest:
    if for_update:
        contest = db.scalar(
            select(Contest)
            .where(Contest.id == contest_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    else:
        contest = db.get(Contest, contest_id)
    if contest is None:
        raise HTTPException(status_code=404, detail="Contest not found.")
    if actor.role != "admin" and contest.created_by != actor.id:
        raise HTTPException(status_code=404, detail="Contest not found.")
    return contest


@router.post("", response_model=ContestSummary, status_code=status.HTTP_201_CREATED)
def create_contest(
    payload: ContestCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ContestSummary:
    _require_origin_and_csrf(request)
    if payload.starts_at.utcoffset() is None or payload.ends_at.utcoffset() is None:
        raise HTTPException(status_code=422, detail="Contest times must include a timezone.")
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(status_code=422, detail="ends_at must be later than starts_at.")
    if payload.freeze_minutes > int((payload.ends_at - payload.starts_at).total_seconds() // 60):
        raise HTTPException(
            status_code=422, detail="Freeze duration cannot exceed contest duration."
        )
    if payload.mode == "custom":
        rank_by = payload.scoring_config.get("rank_by")
        if not isinstance(rank_by, list) or set(payload.scoring_config) != {"rank_by"}:
            raise HTTPException(
                status_code=422, detail="Custom scoring requires only a rank_by list."
            )
        try:
            calculate_custom_standings([], {}, rank_by)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    elif payload.scoring_config:
        raise HTTPException(status_code=422, detail="scoring_config is only used in custom mode.")

    contest = Contest(
        created_by=actor.id,
        title=payload.title,
        description=payload.description,
        mode=payload.mode,
        status=ContestStatus.DRAFT.value,
        starts_at=payload.starts_at,
        ends_at=payload.ends_at,
        penalty_minutes=payload.penalty_minutes,
        freeze_minutes=payload.freeze_minutes,
        is_public=payload.is_public,
        scoring_config=payload.scoring_config,
        scoring_version=CURRENT_CONTEST_SCORING_VERSION,
    )
    db.add(contest)
    db.commit()
    db.refresh(contest)
    return ContestSummary(
        id=contest.id,
        created_by=contest.created_by,
        title=contest.title,
        description=contest.description,
        mode=contest.mode,
        scoring_version=contest.scoring_version,
        status=contest.status,
        starts_at=contest.starts_at,
        ends_at=contest.ends_at,
        is_public=contest.is_public,
    )


@router.post(
    "/{contest_id}/problems",
    response_model=ContestProblemSummary,
    status_code=status.HTTP_201_CREATED,
)
def add_contest_problem(
    contest_id: UUID,
    payload: ContestProblemCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ContestProblemSummary:
    _require_origin_and_csrf(request)
    contest = _owned_contest(db, contest_id, actor, for_update=True)
    if contest.status != ContestStatus.DRAFT.value:
        raise HTTPException(status_code=409, detail="Contest problems are locked after scheduling.")
    version = db.get(ProblemVersion, payload.problem_version_id)
    if version is None or version.status != "published":
        raise HTTPException(status_code=422, detail="Only published problem versions can be used.")
    problem = db.get(Problem, version.problem_id)
    if problem is None or problem.status != "published":
        raise HTTPException(status_code=422, detail="Only published problems can be used.")
    if contest.mode == "acm" and payload.partial_score_enabled:
        raise HTTPException(status_code=422, detail="ACM contests do not support partial scoring.")
    item = ContestProblem(
        contest_id=contest.id,
        problem_version_id=version.id,
        display_order=payload.display_order,
        label=payload.label,
        max_score=payload.max_score,
        partial_score_enabled=payload.partial_score_enabled,
    )
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Problem version or display order is already used in this contest.",
        ) from exc
    return ContestProblemSummary(
        id=item.id,
        problem_version_id=item.problem_version_id,
        display_order=item.display_order,
        label=item.label,
        max_score=item.max_score,
        partial_score_enabled=item.partial_score_enabled,
    )


@router.post("/{contest_id}/schedule", response_model=ContestSummary)
def schedule_contest(
    contest_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ContestSummary:
    _require_origin_and_csrf(request)
    contest = _owned_contest(db, contest_id, actor, for_update=True)
    if contest.status != ContestStatus.DRAFT.value:
        raise HTTPException(status_code=409, detail="Only draft contests can be scheduled.")
    if not db.scalar(
        select(ContestProblem.id).where(ContestProblem.contest_id == contest.id).limit(1)
    ):
        raise HTTPException(status_code=422, detail="Add at least one problem before scheduling.")
    if _aware(contest.starts_at) <= _now():
        raise HTTPException(status_code=422, detail="Contest start time must be in the future.")
    contest.status = ContestStatus.SCHEDULED.value
    db.commit()
    db.refresh(contest)
    return ContestSummary(
        id=contest.id,
        created_by=contest.created_by,
        title=contest.title,
        description=contest.description,
        mode=contest.mode,
        scoring_version=contest.scoring_version,
        status=contest.status,
        starts_at=contest.starts_at,
        ends_at=contest.ends_at,
        is_public=contest.is_public,
    )


@router.get("", response_model=list[ContestSummary])
def list_contests(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ContestSummary]:
    query = select(Contest).order_by(Contest.starts_at.desc())
    if actor.role == "admin":
        pass
    elif actor.role == "teacher":
        visible_statuses = [
            ContestStatus.SCHEDULED.value,
            ContestStatus.RUNNING.value,
            ContestStatus.ENDED.value,
        ]
        query = query.where(
            or_(
                and_(
                    Contest.is_public.is_(True),
                    Contest.status.in_(visible_statuses),
                ),
                Contest.created_by == actor.id,
            )
        )
    else:
        visible_statuses = [
            ContestStatus.SCHEDULED.value,
            ContestStatus.RUNNING.value,
            ContestStatus.ENDED.value,
        ]
        invited_contests = (
            select(ContestParticipant.contest_id)
            .join(Contest, ContestParticipant.contest_id == Contest.id)
            .where(
                ContestParticipant.user_id == actor.id,
                ContestParticipant.status == "registered",
                Contest.status.in_(visible_statuses),
            )
        )
        query = query.where(
            or_(
                and_(
                    Contest.is_public.is_(True),
                    Contest.status.in_(visible_statuses),
                ),
                Contest.id.in_(invited_contests),
            )
        )
    now = _now()
    return [
        ContestSummary(
            id=item.id,
            created_by=item.created_by,
            title=item.title,
            description=item.description,
            mode=item.mode,
            scoring_version=item.scoring_version,
            status=_effective_status(item, now),
            starts_at=item.starts_at,
            ends_at=item.ends_at,
            is_public=item.is_public,
        )
        for item in db.scalars(query)
    ]


@router.post("/{contest_id}/register", status_code=status.HTTP_201_CREATED)
def register_for_contest(
    contest_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("student"))],
) -> dict:
    _require_origin_and_csrf(request)
    contest = db.scalar(
        select(Contest)
        .where(Contest.id == contest_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if contest is None or not contest.is_public:
        raise HTTPException(status_code=404, detail="Contest not found.")
    now = _now()
    if _effective_status(contest, now) != ContestStatus.SCHEDULED.value:
        raise HTTPException(status_code=409, detail="Registration is closed.")
    participant = db.scalar(
        select(ContestParticipant).where(
            ContestParticipant.contest_id == contest.id,
            ContestParticipant.user_id == actor.id,
        )
    )
    if participant is not None:
        if participant.status == "registered":
            raise HTTPException(status_code=409, detail="Already registered.")
        if participant.status == "disqualified":
            raise HTTPException(status_code=409, detail="Disqualified contestants cannot register.")
        participant.status = "registered"
        participant.registered_at = now
    else:
        db.add(ContestParticipant(contest_id=contest.id, user_id=actor.id, registered_at=now))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Already registered.") from exc
    return {"contest_id": contest.id, "user_id": actor.id, "status": "registered"}


@router.get("/{contest_id}/leaderboard", response_model=list[StandingResponse])
def contest_leaderboard(
    contest_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[StandingResponse]:
    contest = db.get(Contest, contest_id)
    if contest is None:
        raise HTTPException(status_code=404, detail="Contest not found.")
    is_owner = actor.role == "admin" or contest.created_by == actor.id
    participant_ids = set(
        db.scalars(
            select(ContestParticipant.user_id).where(
                ContestParticipant.contest_id == contest.id,
                ContestParticipant.status == "registered",
            )
        )
    )
    if not is_owner and actor.id not in participant_ids:
        raise HTTPException(status_code=404, detail="Contest not found.")

    if contest.scoring_version not in SUPPORTED_CONTEST_SCORING_VERSIONS:
        raise HTTPException(status_code=409, detail="Contest scoring version is not supported.")

    contest_problems = list(
        db.scalars(
            select(ContestProblem)
            .where(ContestProblem.contest_id == contest.id)
            .order_by(ContestProblem.display_order)
        )
    )
    max_scores = {str(item.id): item.max_score for item in contest_problems}
    partial_scoring = {str(item.id): item.partial_score_enabled for item in contest_problems}
    version_to_contest_problem = {
        item.problem_version_id: str(item.id) for item in contest_problems
    }

    now = _now()
    freeze_at = _aware(contest.ends_at) - timedelta(minutes=contest.freeze_minutes)
    frozen_for_viewer = (
        not is_owner
        and contest.freeze_minutes > 0
        and _aware(contest.starts_at) <= now < _aware(contest.ends_at)
        and now >= freeze_at
    )
    # Leaderboards need result metadata only; never hydrate source snapshots
    # for every terminal submission in a contest.
    query = select(
        Submission.user_id,
        Submission.problem_version_id,
        Submission.created_at,
        Submission.score,
        Submission.status,
    ).where(
        Submission.contest_id == contest.id,
        Submission.user_id.in_(participant_ids),
        Submission.status.in_(_TERMINAL_SUBMISSION_STATUSES),
    )
    if frozen_for_viewer:
        query = query.where(Submission.created_at < freeze_at)

    attempts: list[ScoringSubmission] = []
    for submission in db.execute(query):
        contest_problem_id = version_to_contest_problem.get(submission.problem_version_id)
        if contest_problem_id is None:
            continue
        created_at = _aware(submission.created_at)
        elapsed = (created_at - _aware(contest.starts_at)).total_seconds()
        if (
            elapsed < 0
            or elapsed >= (_aware(contest.ends_at) - _aware(contest.starts_at)).total_seconds()
        ):
            continue
        attempts.append(
            ScoringSubmission(
                user_id=str(submission.user_id),
                problem_id=contest_problem_id,
                elapsed_seconds=elapsed,
                score=(
                    submission.score
                    if partial_scoring[contest_problem_id]
                    else max_scores[contest_problem_id]
                    if submission.status == "accepted"
                    else 0
                ),
                accepted=submission.status == "accepted",
                penalty_eligible=submission.status not in {"compile_error", "system_error"},
            )
        )

    if contest.mode == "acm":
        standings = calculate_acm_standings(
            attempts,
            set(max_scores),
            penalty_minutes=contest.penalty_minutes,
            participant_ids={str(user_id) for user_id in participant_ids},
        )
    elif contest.mode == "custom":
        standings = calculate_custom_standings(
            attempts,
            max_scores,
            rank_by=contest.scoring_config.get("rank_by", ["total_score", "penalty_seconds"]),
            participant_ids={str(user_id) for user_id in participant_ids},
            penalty_minutes=contest.penalty_minutes,
        )
    else:
        standings = calculate_oi_standings(
            attempts,
            max_scores,
            participant_ids={str(user_id) for user_id in participant_ids},
        )

    attempts_by_user_problem: dict[tuple[str, str], list[ScoringSubmission]] = {}
    for attempt in attempts:
        attempts_by_user_problem.setdefault((attempt.user_id, attempt.problem_id), []).append(
            attempt
        )

    user_ids = [UUID(row.user_id) for row in standings]
    users = (
        {
            user.id: (user.display_name if is_owner else _contestant_alias(contest.id, user.id))
            for user in db.scalars(select(User).where(User.id.in_(user_ids)))
        }
        if user_ids
        else {}
    )
    response_rows: list[StandingResponse] = []
    for row in standings:
        per_problem: list[ProblemStandingResponse] = []
        for contest_problem in contest_problems:
            problem_id = str(contest_problem.id)
            problem_attempts = attempts_by_user_problem.get((row.user_id, problem_id), [])
            problem_penalty = 0
            if contest.mode in {"acm", "custom"}:
                ordered_attempts = sorted(
                    problem_attempts,
                    key=lambda item: (item.elapsed_seconds, not item.accepted),
                )
                wrong_before_acceptance = 0
                accepted = False
                for attempt in ordered_attempts:
                    if not attempt.penalty_eligible:
                        continue
                    if attempt.accepted:
                        accepted = True
                        problem_penalty = (
                            int(attempt.elapsed_seconds)
                            + wrong_before_acceptance * contest.penalty_minutes * 60
                        )
                        break
                    wrong_before_acceptance += 1

            if contest.mode == "acm":
                problem_score = contest_problem.max_score if accepted else 0
                solved = problem_score >= contest_problem.max_score
            else:
                problem_score = max(
                    (min(attempt.score, contest_problem.max_score) for attempt in problem_attempts),
                    default=0,
                )
                solved = problem_score >= contest_problem.max_score
            per_problem.append(
                ProblemStandingResponse(
                    contest_problem_id=contest_problem.id,
                    label=contest_problem.label,
                    score=problem_score,
                    max_score=contest_problem.max_score,
                    solved=solved,
                    attempts=len(problem_attempts),
                    penalty_seconds=problem_penalty,
                )
            )
        response_rows.append(
            StandingResponse(
                rank=row.rank,
                display_name=users.get(UUID(row.user_id), "已注销用户"),
                total_score=row.total_score,
                solved_count=row.solved_count,
                penalty_seconds=row.penalty_seconds,
                problem_scores=per_problem,
            )
        )
    return response_rows


@router.get("/{contest_id}/problems", response_model=list[ContestProblemDetail])
def list_contest_problems(
    contest_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ContestProblemDetail]:
    contest = db.get(Contest, contest_id)
    if contest is None:
        raise HTTPException(status_code=404, detail="Contest not found.")
    is_owner = actor.role == "admin" or contest.created_by == actor.id
    is_participant = (
        db.scalar(
            select(ContestParticipant.id).where(
                ContestParticipant.contest_id == contest.id,
                ContestParticipant.user_id == actor.id,
                ContestParticipant.status == "registered",
            )
        )
        is not None
    )
    if not is_owner and not is_participant:
        raise HTTPException(status_code=404, detail="Contest not found.")
    if not is_owner and _effective_status(contest, _now()) not in {
        ContestStatus.RUNNING.value,
        ContestStatus.ENDED.value,
    }:
        raise HTTPException(status_code=409, detail="Contest problems are not available yet.")

    rows = db.execute(
        select(ContestProblem, ProblemVersion, Problem)
        .join(ProblemVersion, ContestProblem.problem_version_id == ProblemVersion.id)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
        .where(ContestProblem.contest_id == contest.id)
        .order_by(ContestProblem.display_order)
    ).all()
    return [
        ContestProblemDetail(
            id=item.id,
            problem_version_id=item.problem_version_id,
            display_order=item.display_order,
            label=item.label,
            max_score=item.max_score,
            partial_score_enabled=item.partial_score_enabled,
            slug=problem.slug,
            title=problem.title,
            statement_md=version.statement_md,
            input_format=version.input_format,
            output_format=version.output_format,
            constraints_text=version.constraints_text,
            samples=version.samples,
            time_limit_ms=version.time_limit_ms,
            memory_limit_mb=version.memory_limit_mb,
        )
        for item, version, problem in rows
    ]


@router.post(
    "/{contest_id}/participants",
    response_model=ContestParticipantSummary,
    status_code=status.HTTP_201_CREATED,
)
def invite_contest_participant(
    contest_id: UUID,
    payload: ContestParticipantCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ContestParticipantSummary:
    _require_origin_and_csrf(request)
    contest = _owned_contest(db, contest_id, actor, for_update=True)
    now = _now()
    if _effective_status(contest, now) not in {
        ContestStatus.DRAFT.value,
        ContestStatus.SCHEDULED.value,
    }:
        raise HTTPException(status_code=409, detail="Participants are locked after contest start.")
    student = db.get(User, payload.student_id)
    if student is None or student.role != "student" or not student.is_active:
        raise HTTPException(status_code=404, detail="Student not found.")

    participant = db.scalar(
        select(ContestParticipant).where(
            ContestParticipant.contest_id == contest.id,
            ContestParticipant.user_id == student.id,
        )
    )
    if participant is None:
        participant = ContestParticipant(
            contest_id=contest.id,
            user_id=student.id,
            status="registered",
            registered_at=now,
        )
        db.add(participant)
    elif participant.status == "disqualified":
        raise HTTPException(
            status_code=409,
            detail="A disqualified participant cannot be re-invited.",
        )
    elif participant.status == "withdrawn":
        participant.status = "registered"
        participant.registered_at = now
    elif participant.status != "registered":
        raise HTTPException(status_code=409, detail="Participant status cannot be reactivated.")
    db.commit()
    db.refresh(participant)
    return ContestParticipantSummary(
        user_id=student.id,
        display_name=student.display_name,
        username=student.username,
        status=participant.status,
        registered_at=participant.registered_at,
    )


@router.post(
    "/{contest_id}/classrooms",
    response_model=ContestClassroomInviteSummary,
    status_code=status.HTTP_200_OK,
)
def invite_classroom_to_contest(
    contest_id: UUID,
    payload: ContestClassroomInviteRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ContestClassroomInviteSummary:
    """Register all active members of a teacher-owned classroom for a private contest."""
    _require_origin_and_csrf(request)
    contest = _owned_contest(db, contest_id, actor, for_update=True)
    now = _now()
    if _effective_status(contest, now) not in {
        ContestStatus.DRAFT.value,
        ContestStatus.SCHEDULED.value,
    }:
        raise HTTPException(status_code=409, detail="Participants are locked after contest start.")

    classroom = db.get(Classroom, payload.classroom_id)
    if (
        classroom is None
        or classroom.status != "active"
        or (actor.role != "admin" and classroom.teacher_id != actor.id)
    ):
        raise HTTPException(status_code=404, detail="Classroom not found.")

    student_ids = list(
        db.scalars(
            select(ClassroomMembership.student_id)
            .join(User, ClassroomMembership.student_id == User.id)
            .where(
                ClassroomMembership.classroom_id == classroom.id,
                ClassroomMembership.status == "active",
                User.role == "student",
                User.is_active.is_(True),
            )
        ).all()
    )
    existing_rows = (
        db.scalars(
            select(ContestParticipant).where(
                ContestParticipant.contest_id == contest.id,
                ContestParticipant.user_id.in_(student_ids),
            )
        ).all()
        if student_ids
        else []
    )
    existing_by_user = {item.user_id: item for item in existing_rows}
    invited_count = 0
    already_registered_count = 0
    disqualified_count = 0

    for student_id in student_ids:
        existing = existing_by_user.get(student_id)
        if existing is None:
            db.add(
                ContestParticipant(
                    contest_id=contest.id,
                    user_id=student_id,
                    status="registered",
                    registered_at=now,
                )
            )
            invited_count += 1
        elif existing.status == "withdrawn":
            existing.status = "registered"
            existing.registered_at = now
            invited_count += 1
        elif existing.status == "disqualified":
            disqualified_count += 1
        else:
            already_registered_count += 1

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Contest participants changed concurrently; reload and retry.",
        ) from exc

    return ContestClassroomInviteSummary(
        classroom_id=classroom.id,
        invited_count=invited_count,
        already_registered_count=already_registered_count,
        disqualified_count=disqualified_count,
    )


@router.post("/{contest_id}/participants/{student_id}/disqualify")
def disqualify_contest_participant(
    contest_id: UUID,
    student_id: UUID,
    payload: ContestDisqualificationRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> dict:
    """Record an auditable owner/admin decision to disqualify a contestant."""
    _require_origin_and_csrf(request)
    contest = _owned_contest(db, contest_id, actor, for_update=True)
    participant = db.scalar(
        select(ContestParticipant)
        .where(
            ContestParticipant.contest_id == contest.id,
            ContestParticipant.user_id == student_id,
        )
        .with_for_update()
    )
    if participant is None:
        raise HTTPException(status_code=404, detail="Contest participant not found.")
    if participant.status == "disqualified":
        return {
            "contest_id": contest.id,
            "user_id": student_id,
            "status": "disqualified",
            "disqualified_at": participant.disqualified_at,
            "reason": participant.disqualification_reason,
        }
    if participant.status != "registered":
        raise HTTPException(status_code=409, detail="Only registered contestants can be disqualified.")
    reason = payload.reason.strip()
    if len(reason) < 3:
        raise HTTPException(status_code=422, detail="Disqualification reason is required.")
    participant.status = "disqualified"
    participant.disqualified_by = actor.id
    participant.disqualified_at = _now()
    participant.disqualification_reason = reason
    db.commit()
    return {
        "contest_id": contest.id,
        "user_id": student_id,
        "status": "disqualified",
        "disqualified_at": participant.disqualified_at,
        "reason": participant.disqualification_reason,
    }


@router.get(
    "/{contest_id}/participants",
    response_model=list[ContestParticipantSummary],
)
def list_contest_participants(
    contest_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> list[ContestParticipantSummary]:
    contest = _owned_contest(db, contest_id, actor)
    rows = db.execute(
        select(ContestParticipant, User)
        .join(User, ContestParticipant.user_id == User.id)
        .where(ContestParticipant.contest_id == contest.id)
        .order_by(ContestParticipant.registered_at, User.username)
    ).all()
    disqualifier_ids = {
        participant.disqualified_by
        for participant, _user in rows
        if participant.disqualified_by is not None
    }
    disqualifier_names = (
        {
            user.id: user.display_name or user.username
            for user in db.scalars(select(User).where(User.id.in_(disqualifier_ids)))
        }
        if disqualifier_ids
        else {}
    )
    return [
        ContestParticipantSummary(
            user_id=user.id,
            display_name=user.display_name,
            username=user.username,
            status=participant.status,
            registered_at=participant.registered_at,
            disqualified_by=participant.disqualified_by,
            disqualified_by_name=disqualifier_names.get(participant.disqualified_by),
            disqualified_at=participant.disqualified_at,
            disqualification_reason=participant.disqualification_reason,
        )
        for participant, user in rows
    ]



def _spreadsheet_safe_text(value: str) -> str:
    """Prevent untrusted text from being interpreted as a spreadsheet formula."""
    if value.lstrip(" \\t\\r\\n").startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@router.get("/{contest_id}/leaderboard.csv")
def export_contest_leaderboard_csv(
    contest_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> StreamingResponse:
    """Export the owner-visible standings as an Excel-friendly UTF-8 CSV."""
    contest = _owned_contest(db, contest_id, actor)
    standings = contest_leaderboard(contest_id, actor, db)
    contest_problems = list(
        db.scalars(
            select(ContestProblem)
            .where(ContestProblem.contest_id == contest.id)
            .order_by(ContestProblem.display_order)
        )
    )

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        [
            "排名",
            "选手",
            "总分",
            "解题数",
            "罚时（秒）",
            *[
                column
                for problem in contest_problems
                for column in (\n                    f"{_spreadsheet_safe_text(problem.label)}得分",\n                    f"{_spreadsheet_safe_text(problem.label)}尝试次数",\n                )
            ],
        ]
    )
    for row in standings:
        score_by_problem = {
            item.contest_problem_id: item for item in row.problem_scores
        }
        writer.writerow(
            [
                row.rank,
                _spreadsheet_safe_text(row.display_name),
                row.total_score,
                row.solved_count,
                row.penalty_seconds,
                *[
                    value
                    for problem in contest_problems
                    for value in (
                        score_by_problem[str(problem.id)].score,
                        score_by_problem[str(problem.id)].attempts,
                    )
                ],
            ]
        )

    content = chr(0xFEFF) + output.getvalue()
    output.close()
    return StreamingResponse(
        iter([content]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="contest-{contest.id}-leaderboard.csv"'
            )
        },
    )
