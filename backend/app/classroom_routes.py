"""Classroom and assignment APIs with explicit teacher ownership checks."""

from collections import Counter
from datetime import UTC, date, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.curriculum_catalog import get_knowledge_point
from app.db import get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    LessonAttendance,
    LessonProgress,
    LessonSession,
    Problem,
    ProblemVersion,
    Submission,
)
from app.lesson_content import list_lessons
from app.models import User

router = APIRouter(tags=["classrooms", "assignments"])

_CLASSROOM_ANALYSIS_LIMIT = 500
_CLASSROOM_RECENT_FAILURE_LIMIT = 10
_CLASSROOM_EVIDENCE_LIMIT = 5


class ClassroomCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    teacher_id: UUID | None = None


class StudentMembershipRequest(BaseModel):
    student_id: UUID


class AssignmentCreateRequest(BaseModel):
    problem_version_id: UUID
    title: str = Field(min_length=1, max_length=200)
    instructions: str = Field(default="", max_length=10_000)
    available_at: datetime | None = None
    due_at: datetime | None = None


class ClassroomSummary(BaseModel):
    id: UUID
    name: str
    teacher_id: UUID
    status: str
    student_count: int


class AssignableProblemVersionSummary(BaseModel):
    id: UUID
    slug: str
    title: str
    version: int


class AssignmentSummary(BaseModel):
    id: UUID
    classroom_id: UUID
    title: str
    instructions: str
    problem_version_id: UUID
    problem_slug: str
    problem_title: str
    status: str
    available_at: datetime | None
    due_at: datetime | None


class AssignmentStudentProgress(BaseModel):
    student_id: UUID
    username: str
    display_name: str
    submission_count: int
    latest_status: str | None
    latest_score: int | None
    latest_submitted_at: datetime | None
    best_score: int | None
    accepted: bool
    pending: bool
    system_error_count: int


class ClassroomKnowledgePointProgress(BaseModel):
    id: str
    title: str
    attempts: int
    accepted_attempts: int
    failed_attempts: int
    failure_rate: float
    review_signal: str
    error_types: dict[str, int]
    evidence_submission_ids: list[UUID]


class ClassroomRecentFailure(BaseModel):
    submission_id: UUID
    problem_slug: str
    problem_title: str
    status: str
    score: int
    created_at: datetime
    knowledge_points: list[str]


class ClassroomStudentLearningSummary(BaseModel):
    student_id: UUID
    username: str
    display_name: str
    total_submission_count: int
    total_lesson_count: int
    completed_lesson_count: int
    lesson_completion_rate: float
    analyzed_submission_count: int
    pending_submission_count: int
    system_error_count: int
    analysis_limit_reached: bool
    knowledge_points: list[ClassroomKnowledgePointProgress]
    recent_failures: list[ClassroomRecentFailure]


class ClassroomCurriculumLessonProgress(BaseModel):
    lesson_id: str
    title: str
    completed_student_count: int
    completion_rate: float


class ClassroomCurriculumStageProgress(BaseModel):
    stage: str
    stage_label: str
    total_lesson_count: int
    completed_lesson_marks: int
    completion_rate: float
    students_completed_all_lessons: int
    lessons: list[ClassroomCurriculumLessonProgress]


class ClassroomCurriculumProgress(BaseModel):
    classroom_id: UUID
    active_student_count: int
    total_lesson_count: int
    completed_lesson_marks: int
    completion_rate: float
    stages: list[ClassroomCurriculumStageProgress]


class ClassroomStudentLessonDetail(BaseModel):
    lesson_id: str
    title: str
    stage: str
    completed: bool
    completed_at: datetime | None


class ClassroomStudentCurriculumDetail(BaseModel):
    classroom_id: UUID
    student_id: UUID
    total_lesson_count: int
    completed_lesson_count: int
    completion_rate: float
    lessons: list[ClassroomStudentLessonDetail]


class ClassroomDailyLearningProgress(BaseModel):
    day: date
    total_submissions: int
    completed_submissions: int
    accepted_submissions: int
    failed_submissions: int
    pending_submissions: int
    system_errors: int
    active_students: int


def _get_owned_classroom(db: Session, classroom_id: UUID, actor: User) -> Classroom:
    classroom = db.get(Classroom, classroom_id)
    if classroom is None:
        raise HTTPException(status_code=404, detail="Classroom not found.")
    if actor.role != "admin" and classroom.teacher_id != actor.id:
        raise HTTPException(status_code=404, detail="Classroom not found.")
    if classroom.status != "active":
        raise HTTPException(status_code=409, detail="Archived classrooms cannot be changed.")
    return classroom


@router.post(
    "/api/v1/teacher/classrooms",
    response_model=ClassroomSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_classroom(
    payload: ClassroomCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> ClassroomSummary:
    _require_origin_and_csrf(request)
    if actor.role == "teacher":
        teacher_id = actor.id
        if payload.teacher_id is not None and payload.teacher_id != actor.id:
            raise HTTPException(
                status_code=403, detail="Teachers can only create their own classes."
            )
    else:
        if payload.teacher_id is None:
            raise HTTPException(
                status_code=422, detail="teacher_id is required for administrators."
            )
        teacher_id = payload.teacher_id
        teacher = db.get(User, teacher_id)
        if teacher is None or teacher.role != "teacher" or not teacher.is_active:
            raise HTTPException(status_code=422, detail="A valid active teacher is required.")

    classroom = Classroom(teacher_id=teacher_id, name=payload.name)
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return ClassroomSummary(
        id=classroom.id,
        name=classroom.name,
        teacher_id=classroom.teacher_id,
        status=classroom.status,
        student_count=0,
    )


@router.get("/api/v1/classrooms", response_model=list[ClassroomSummary])
def list_classrooms(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ClassroomSummary]:
    if actor.role == "admin":
        query = select(Classroom)
    elif actor.role == "teacher":
        query = select(Classroom).where(Classroom.teacher_id == actor.id)
    else:
        query = (
            select(Classroom)
            .join(ClassroomMembership, ClassroomMembership.classroom_id == Classroom.id)
            .where(
                ClassroomMembership.student_id == actor.id,
                ClassroomMembership.status == "active",
                Classroom.status == "active",
            )
        )
    classrooms = list(db.scalars(query.order_by(Classroom.created_at.desc())))
    if not classrooms:
        return []

    # Count active members for the complete visible classroom set in one query.
    member_counts = dict(
        db.execute(
            select(ClassroomMembership.classroom_id, func.count())
            .where(
                ClassroomMembership.classroom_id.in_([item.id for item in classrooms]),
                ClassroomMembership.status == "active",
            )
            .group_by(ClassroomMembership.classroom_id)
        ).all()
    )
    return [
        ClassroomSummary(
            id=classroom.id,
            name=classroom.name,
            teacher_id=classroom.teacher_id,
            status=classroom.status,
            student_count=member_counts.get(classroom.id, 0),
        )
        for classroom in classrooms
    ]


@router.post(
    "/api/v1/teacher/classrooms/{classroom_id}/students",
    status_code=status.HTTP_200_OK,
)
def add_student_to_classroom(
    classroom_id: UUID,
    payload: StudentMembershipRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> dict:
    _require_origin_and_csrf(request)
    classroom = _get_owned_classroom(db, classroom_id, actor)
    # Serialize roster changes with lesson-session creation for this classroom.
    db.scalar(select(Classroom.id).where(Classroom.id == classroom.id).with_for_update())
    student = db.get(User, payload.student_id)
    if student is None or student.role != "student" or not student.is_active:
        raise HTTPException(status_code=404, detail="Student not found.")
    db.scalar(select(User.id).where(User.id == student.id).with_for_update())

    membership = db.scalar(
        select(ClassroomMembership).where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.student_id == student.id,
        )
    )
    if membership is not None and membership.status == "active":
        raise HTTPException(status_code=409, detail="Student is already in this class.")

    now = datetime.now(UTC)
    upcoming_sessions = list(
        db.scalars(
            select(LessonSession)
            .where(
                LessonSession.classroom_id == classroom.id,
                LessonSession.status == "scheduled",
                LessonSession.starts_at > now,
            )
            .order_by(LessonSession.starts_at, LessonSession.id)
            .with_for_update()
        )
    )
    if upcoming_sessions:
        overlaps = or_(
            *[
                and_(
                    LessonSession.starts_at < lesson.ends_at,
                    LessonSession.ends_at > lesson.starts_at,
                )
                for lesson in upcoming_sessions
            ]
        )
        conflict = db.scalar(
            select(LessonSession.id)
            .join(Classroom, Classroom.id == LessonSession.classroom_id)
            .join(
                ClassroomMembership,
                ClassroomMembership.classroom_id == LessonSession.classroom_id,
            )
            .where(
                Classroom.status == "active",
                ClassroomMembership.student_id == student.id,
                ClassroomMembership.status == "active",
                LessonSession.classroom_id != classroom.id,
                LessonSession.status == "scheduled",
                overlaps,
            )
            .limit(1)
        )
        if conflict is not None:
            raise HTTPException(
                status_code=409,
                detail="Student has an overlapping lesson in another classroom.",
            )

    if membership is not None:
        membership.status = "active"
        membership.joined_at = func.now()
    else:
        membership = ClassroomMembership(
            classroom_id=classroom.id,
            student_id=student.id,
            status="active",
        )
        db.add(membership)

    upcoming_ids = [lesson.id for lesson in upcoming_sessions]
    if upcoming_ids:
        existing_attendance_ids = set(
            db.scalars(
                select(LessonAttendance.session_id).where(
                    LessonAttendance.student_id == student.id,
                    LessonAttendance.session_id.in_(upcoming_ids),
                )
            )
        )
        db.add_all(
            [
                LessonAttendance(
                    session_id=lesson.id,
                    student_id=student.id,
                    status="pending",
                )
                for lesson in upcoming_sessions
                if lesson.id not in existing_attendance_ids
            ]
        )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Student is already in this class.") from exc
    return {"classroom_id": classroom.id, "student_id": student.id, "status": "active"}


@router.get(
    "/api/v1/assignable-problem-versions",
    response_model=list[AssignableProblemVersionSummary],
)
def list_assignable_problem_versions(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[AssignableProblemVersionSummary]:
    """Return only published versions that can safely be selected for assignments."""
    if actor.role == "student":
        return []
    rows = db.execute(
        select(ProblemVersion, Problem)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
        .where(ProblemVersion.status == "published", Problem.status == "published")
        .order_by(Problem.title, ProblemVersion.version.desc())
    ).all()
    return [
        AssignableProblemVersionSummary(
            id=version.id,
            slug=problem.slug,
            title=problem.title,
            version=version.version,
        )
        for version, problem in rows
    ]


@router.post(
    "/api/v1/teacher/classrooms/{classroom_id}/assignments",
    response_model=AssignmentSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    classroom_id: UUID,
    payload: AssignmentCreateRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> AssignmentSummary:
    _require_origin_and_csrf(request)
    classroom = _get_owned_classroom(db, classroom_id, actor)
    version = db.get(ProblemVersion, payload.problem_version_id)
    if version is None or version.status != "published":
        raise HTTPException(
            status_code=422, detail="Only published problem versions can be assigned."
        )
    problem = db.get(Problem, version.problem_id)
    if problem is None or problem.status != "published":
        raise HTTPException(status_code=422, detail="Only published problems can be assigned.")
    for value in (payload.available_at, payload.due_at):
        if value is not None and value.utcoffset() is None:
            raise HTTPException(status_code=422, detail="Assignment times must include a timezone.")
    if (
        payload.available_at is not None
        and payload.due_at is not None
        and payload.due_at <= payload.available_at
    ):
        raise HTTPException(status_code=422, detail="due_at must be later than available_at.")

    assignment = Assignment(
        classroom_id=classroom.id,
        created_by=actor.id,
        problem_version_id=version.id,
        title=payload.title,
        instructions=payload.instructions,
        status="published",
        available_at=payload.available_at,
        due_at=payload.due_at,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return AssignmentSummary(
        id=assignment.id,
        classroom_id=assignment.classroom_id,
        title=assignment.title,
        instructions=assignment.instructions,
        problem_version_id=assignment.problem_version_id,
        problem_slug=problem.slug,
        problem_title=problem.title,
        status=assignment.status,
        available_at=assignment.available_at,
        due_at=assignment.due_at,
    )


@router.get("/api/v1/assignments", response_model=list[AssignmentSummary])
def list_assignments(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[AssignmentSummary]:
    current_time = datetime.now(UTC)
    query = (
        select(Assignment, ProblemVersion, Problem)
        .join(Classroom, Assignment.classroom_id == Classroom.id)
        .join(ProblemVersion, Assignment.problem_version_id == ProblemVersion.id)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
    )
    if actor.role == "admin":
        pass
    elif actor.role == "teacher":
        query = query.where(Classroom.teacher_id == actor.id)
    else:
        query = query.join(
            ClassroomMembership,
            ClassroomMembership.classroom_id == Classroom.id,
        ).where(
            ClassroomMembership.student_id == actor.id,
            ClassroomMembership.status == "active",
            Assignment.status == "published",
            Classroom.status == "active",
            or_(Assignment.available_at.is_(None), Assignment.available_at <= current_time),
        )
    rows = db.execute(query.order_by(Assignment.created_at.desc())).all()
    return [
        AssignmentSummary(
            id=assignment.id,
            classroom_id=assignment.classroom_id,
            title=assignment.title,
            instructions=assignment.instructions,
            problem_version_id=assignment.problem_version_id,
            problem_slug=problem.slug,
            problem_title=problem.title,
            status=assignment.status,
            available_at=assignment.available_at,
            due_at=assignment.due_at,
        )
        for assignment, _version, problem in rows
    ]


@router.get(
    "/api/v1/teacher/classrooms/{classroom_id}/assignments/{assignment_id}/progress",
    response_model=list[AssignmentStudentProgress],
)
def read_assignment_progress(
    classroom_id: UUID,
    assignment_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> list[AssignmentStudentProgress]:
    """Return a teacher-safe progress summary without exposing student source code."""
    classroom = db.get(Classroom, classroom_id)
    if classroom is None or (actor.role != "admin" and classroom.teacher_id != actor.id):
        raise HTTPException(status_code=404, detail="Assignment not found.")
    assignment = db.get(Assignment, assignment_id)
    if assignment is None or assignment.classroom_id != classroom.id:
        raise HTTPException(status_code=404, detail="Assignment not found.")

    students = db.execute(
        select(User.id, User.username, User.display_name)
        .join(ClassroomMembership, ClassroomMembership.student_id == User.id)
        .where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.status == "active",
            User.role == "student",
            User.is_active.is_(True),
        )
        .order_by(User.display_name, User.username, User.id)
    ).all()

    pending_statuses = ("queued", "compiling", "judging")
    completed_statuses = (
        "accepted",
        "wrong_answer",
        "time_limit_exceeded",
        "memory_limit_exceeded",
        "runtime_error",
        "compile_error",
    )
    aggregates = db.execute(
        select(
            Submission.user_id,
            func.count(Submission.id).label("submission_count"),
            func.max(
                case(
                    (Submission.status.in_(completed_statuses), Submission.score),
                    else_=None,
                )
            ).label("best_score"),
            func.max(case((Submission.status == "accepted", 1), else_=0)).label("accepted"),
            func.max(case((Submission.status.in_(pending_statuses), 1), else_=0)).label("pending"),
            func.sum(case((Submission.status == "system_error", 1), else_=0)).label(
                "system_error_count"
            ),
        )
        .where(Submission.assignment_id == assignment.id)
        .group_by(Submission.user_id)
    ).all()
    aggregate_by_student = {row.user_id: row for row in aggregates}

    latest_submissions = (
        select(
            Submission.user_id.label("user_id"),
            Submission.status.label("status"),
            Submission.score.label("score"),
            Submission.created_at.label("created_at"),
            func.row_number()
            .over(
                partition_by=Submission.user_id,
                order_by=(Submission.created_at.desc(), Submission.id.desc()),
            )
            .label("row_number"),
        )
        .where(Submission.assignment_id == assignment.id)
        .subquery()
    )
    latest_by_student = {
        row.user_id: row
        for row in db.execute(
            select(
                latest_submissions.c.user_id,
                latest_submissions.c.status,
                latest_submissions.c.score,
                latest_submissions.c.created_at,
            ).where(latest_submissions.c.row_number == 1)
        ).all()
    }

    results = []
    for student_id, username, display_name in students:
        aggregate = aggregate_by_student.get(student_id)
        latest = latest_by_student.get(student_id)
        results.append(
            AssignmentStudentProgress(
                student_id=student_id,
                username=username,
                display_name=display_name,
                submission_count=aggregate.submission_count if aggregate else 0,
                latest_status=latest.status if latest else None,
                latest_score=latest.score if latest else None,
                latest_submitted_at=latest.created_at if latest else None,
                best_score=aggregate.best_score if aggregate else None,
                accepted=bool(aggregate.accepted) if aggregate else False,
                pending=bool(aggregate.pending) if aggregate else False,
                system_error_count=aggregate.system_error_count if aggregate else 0,
            )
        )
    return results


@router.get(
    "/api/v1/teacher/classrooms/{classroom_id}/learning",
    response_model=list[ClassroomStudentLearningSummary],
)
def read_classroom_learning_summary(
    classroom_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> list[ClassroomStudentLearningSummary]:
    """Return evidence-based learning summaries for active students in an owned class."""
    classroom = db.get(Classroom, classroom_id)
    if classroom is None or (actor.role != "admin" and classroom.teacher_id != actor.id):
        raise HTTPException(status_code=404, detail="Classroom not found.")

    students = db.execute(
        select(User.id, User.username, User.display_name)
        .join(ClassroomMembership, ClassroomMembership.student_id == User.id)
        .where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.status == "active",
            User.role == "student",
            User.is_active.is_(True),
        )
        .order_by(User.display_name, User.username, User.id)
    ).all()
    if not students:
        return []

    student_ids = [student.id for student in students]
    lesson_ids = [lesson["id"] for lesson in list_lessons(None)]
    total_lesson_count = len(lesson_ids)
    lesson_completion_rows = db.execute(
        select(
            LessonProgress.user_id,
            func.count(LessonProgress.id).label("completed_count"),
        )
        .where(
            LessonProgress.user_id.in_(student_ids),
            LessonProgress.lesson_id.in_(lesson_ids),
        )
        .group_by(LessonProgress.user_id)
    ).all()
    lesson_completion_counts = {
        row.user_id: int(row.completed_count or 0) for row in lesson_completion_rows
    }
    classroom_assignment_ids = select(Assignment.id).where(Assignment.classroom_id == classroom.id)
    pending_statuses = ("queued", "compiling", "judging")
    terminal_statuses = (
        "accepted",
        "wrong_answer",
        "time_limit_exceeded",
        "memory_limit_exceeded",
        "runtime_error",
        "compile_error",
    )
    failure_statuses = set(terminal_statuses) - {"accepted"}

    count_rows = db.execute(
        select(
            Submission.user_id,
            func.count(Submission.id).label("total_count"),
            func.sum(case((Submission.status.in_(pending_statuses), 1), else_=0)).label(
                "pending_count"
            ),
            func.sum(case((Submission.status == "system_error", 1), else_=0)).label(
                "system_error_count"
            ),
            func.sum(case((Submission.status.in_(terminal_statuses), 1), else_=0)).label(
                "terminal_count"
            ),
        )
        .where(
            Submission.user_id.in_(student_ids),
            Submission.assignment_id.in_(classroom_assignment_ids),
        )
        .group_by(Submission.user_id)
    ).all()
    counts = {row.user_id: row for row in count_rows}

    latest_terminal = (
        select(
            Submission.id.label("submission_id"),
            Submission.user_id.label("user_id"),
            Submission.status.label("status"),
            Submission.score.label("score"),
            Submission.created_at.label("created_at"),
            Problem.slug.label("problem_slug"),
            Problem.title.label("problem_title"),
            ProblemVersion.knowledge_point_ids.label("knowledge_point_ids"),
            func.row_number()
            .over(
                partition_by=Submission.user_id,
                order_by=(Submission.created_at.desc(), Submission.id.desc()),
            )
            .label("row_number"),
        )
        .join(ProblemVersion, Submission.problem_version_id == ProblemVersion.id)
        .join(Problem, ProblemVersion.problem_id == Problem.id)
        .where(
            Submission.user_id.in_(student_ids),
            Submission.assignment_id.in_(classroom_assignment_ids),
            Submission.status.in_(terminal_statuses),
        )
        .subquery()
    )
    analysis_rows = db.execute(
        select(latest_terminal)
        .where(latest_terminal.c.row_number <= _CLASSROOM_ANALYSIS_LIMIT)
        .order_by(
            latest_terminal.c.user_id,
            latest_terminal.c.created_at.desc(),
            latest_terminal.c.submission_id.desc(),
        )
    ).all()

    rows_by_student: dict[UUID, list] = {}
    for row in analysis_rows:
        rows_by_student.setdefault(row.user_id, []).append(row)

    summaries: list[ClassroomStudentLearningSummary] = []
    for student in students:
        count = counts.get(student.id)
        attempts_by_point: dict[str, dict] = {}
        recent_failures: list[ClassroomRecentFailure] = []
        for row in rows_by_student.get(student.id, []):
            point_ids = list(dict.fromkeys(row.knowledge_point_ids or []))
            point_titles: list[str] = []
            for point_id in point_ids:
                if not isinstance(point_id, str):
                    continue
                point = get_knowledge_point(point_id)
                if point is None:
                    continue
                point_titles.append(point["title"])
                aggregate = attempts_by_point.setdefault(
                    point_id,
                    {
                        "point": point,
                        "attempts": 0,
                        "accepted_attempts": 0,
                        "failed_attempts": 0,
                        "error_types": Counter(),
                        "evidence_submission_ids": [],
                    },
                )
                aggregate["attempts"] += 1
                if len(aggregate["evidence_submission_ids"]) < _CLASSROOM_EVIDENCE_LIMIT:
                    aggregate["evidence_submission_ids"].append(row.submission_id)
                if row.status == "accepted":
                    aggregate["accepted_attempts"] += 1
                else:
                    aggregate["failed_attempts"] += 1
                    aggregate["error_types"][row.status] += 1
            if (
                row.status in failure_statuses
                and len(recent_failures) < _CLASSROOM_RECENT_FAILURE_LIMIT
            ):
                recent_failures.append(
                    ClassroomRecentFailure(
                        submission_id=row.submission_id,
                        problem_slug=row.problem_slug,
                        problem_title=row.problem_title,
                        status=row.status,
                        score=row.score,
                        created_at=row.created_at,
                        knowledge_points=point_titles,
                    )
                )

        point_progress: list[ClassroomKnowledgePointProgress] = []
        for point_id, aggregate in attempts_by_point.items():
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
            point_progress.append(
                ClassroomKnowledgePointProgress(
                    id=point_id,
                    title=point["title"],
                    attempts=attempts,
                    accepted_attempts=aggregate["accepted_attempts"],
                    failed_attempts=failures,
                    failure_rate=round(failure_rate, 4),
                    review_signal=review_signal,
                    error_types=dict(aggregate["error_types"]),
                    evidence_submission_ids=aggregate["evidence_submission_ids"],
                )
            )
        point_progress.sort(
            key=lambda item: (
                item.review_signal != "needs_review",
                -item.failure_rate,
                -item.attempts,
                item.title,
            )
        )
        summaries.append(
            ClassroomStudentLearningSummary(
                student_id=student.id,
                username=student.username,
                display_name=student.display_name,
                total_submission_count=int(count.total_count) if count else 0,
                total_lesson_count=total_lesson_count,
                completed_lesson_count=lesson_completion_counts.get(student.id, 0),
                lesson_completion_rate=(
                    round(lesson_completion_counts.get(student.id, 0) / total_lesson_count, 4)
                    if total_lesson_count
                    else 0.0
                ),
                analyzed_submission_count=len(rows_by_student.get(student.id, [])),
                pending_submission_count=int(count.pending_count or 0) if count else 0,
                system_error_count=int(count.system_error_count or 0) if count else 0,
                analysis_limit_reached=bool(
                    count and count.terminal_count > _CLASSROOM_ANALYSIS_LIMIT
                ),
                knowledge_points=point_progress,
                recent_failures=recent_failures,
            )
        )
    return summaries


@router.get(
    "/api/v1/teacher/classrooms/{classroom_id}/learning/curriculum",
    response_model=ClassroomCurriculumProgress,
)
def read_classroom_curriculum_progress(
    classroom_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> ClassroomCurriculumProgress:
    """Aggregate published lesson completion for current active students in an owned class."""
    classroom = db.get(Classroom, classroom_id)
    if classroom is None or (actor.role != "admin" and classroom.teacher_id != actor.id):
        raise HTTPException(status_code=404, detail="Classroom not found.")

    student_ids = list(
        db.scalars(
            select(User.id)
            .join(ClassroomMembership, ClassroomMembership.student_id == User.id)
            .where(
                ClassroomMembership.classroom_id == classroom.id,
                ClassroomMembership.status == "active",
                User.role == "student",
                User.is_active.is_(True),
            )
        )
    )
    lessons = list_lessons(None)
    lesson_ids = [lesson["id"] for lesson in lessons]
    lesson_counts: dict[str, int] = {}
    if student_ids and lesson_ids:
        lesson_counts = {
            row.lesson_id: int(row.completed_count or 0)
            for row in db.execute(
                select(
                    LessonProgress.lesson_id,
                    func.count(LessonProgress.id).label("completed_count"),
                )
                .where(
                    LessonProgress.user_id.in_(student_ids),
                    LessonProgress.lesson_id.in_(lesson_ids),
                )
                .group_by(LessonProgress.lesson_id)
            ).all()
        }

    stage_labels = {
        "beginner": "入门级",
        "intermediate": "提高级",
        "noi": "NOI级",
    }
    lessons_by_stage: dict[str, list[dict]] = {}
    for lesson in lessons:
        lessons_by_stage.setdefault(lesson["stage"], []).append(lesson)

    total_completed_marks = sum(lesson_counts.values())
    total_possible_marks = len(lessons) * len(student_ids)
    stages: list[ClassroomCurriculumStageProgress] = []
    for stage, stage_lessons in lessons_by_stage.items():
        stage_completed_marks = sum(lesson_counts.get(item["id"], 0) for item in stage_lessons)
        stage_possible_marks = len(stage_lessons) * len(student_ids)
        completed_all = 0
        if student_ids and stage_lessons:
            completed_by_student = db.execute(
                select(
                    LessonProgress.user_id,
                    func.count(LessonProgress.id).label("completed_count"),
                )
                .where(
                    LessonProgress.user_id.in_(student_ids),
                    LessonProgress.lesson_id.in_([item["id"] for item in stage_lessons]),
                )
                .group_by(LessonProgress.user_id)
            ).all()
            completed_all = sum(
                1 for row in completed_by_student if row.completed_count == len(stage_lessons)
            )
        stages.append(
            ClassroomCurriculumStageProgress(
                stage=stage,
                stage_label=stage_labels.get(stage, stage),
                total_lesson_count=len(stage_lessons),
                completed_lesson_marks=stage_completed_marks,
                completion_rate=(
                    round(stage_completed_marks / stage_possible_marks, 4)
                    if stage_possible_marks
                    else 0.0
                ),
                students_completed_all_lessons=completed_all,
                lessons=[
                    ClassroomCurriculumLessonProgress(
                        lesson_id=item["id"],
                        title=item["title"],
                        completed_student_count=lesson_counts.get(item["id"], 0),
                        completion_rate=(
                            round(lesson_counts.get(item["id"], 0) / len(student_ids), 4)
                            if student_ids
                            else 0.0
                        ),
                    )
                    for item in stage_lessons
                ],
            )
        )

    return ClassroomCurriculumProgress(
        classroom_id=classroom.id,
        active_student_count=len(student_ids),
        total_lesson_count=len(lessons),
        completed_lesson_marks=total_completed_marks,
        completion_rate=(
            round(total_completed_marks / total_possible_marks, 4) if total_possible_marks else 0.0
        ),
        stages=stages,
    )


@router.get(
    "/api/v1/teacher/classrooms/{classroom_id}/learning/curriculum/students/{student_id}",
    response_model=ClassroomStudentCurriculumDetail,
)
def read_classroom_student_curriculum_progress(
    classroom_id: UUID,
    student_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
) -> ClassroomStudentCurriculumDetail:
    """Return a student's lesson markers only to the teacher who owns their active class."""
    classroom = db.get(Classroom, classroom_id)
    if classroom is None or (actor.role != "admin" and classroom.teacher_id != actor.id):
        raise HTTPException(status_code=404, detail="Classroom not found.")

    active_student_id = db.scalar(
        select(User.id)
        .join(ClassroomMembership, ClassroomMembership.student_id == User.id)
        .where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.student_id == student_id,
            ClassroomMembership.status == "active",
            User.role == "student",
            User.is_active.is_(True),
        )
    )
    if active_student_id is None:
        raise HTTPException(status_code=404, detail="Active classroom student not found.")

    lessons = list_lessons(None)
    lesson_ids = [lesson["id"] for lesson in lessons]
    completed_at_by_lesson = (
        {
            row.lesson_id: row.completed_at
            for row in db.execute(
                select(LessonProgress.lesson_id, LessonProgress.completed_at).where(
                    LessonProgress.user_id == active_student_id,
                    LessonProgress.lesson_id.in_(lesson_ids),
                )
            ).all()
        }
        if lesson_ids
        else {}
    )
    completed_count = len(completed_at_by_lesson)
    return ClassroomStudentCurriculumDetail(
        classroom_id=classroom.id,
        student_id=active_student_id,
        total_lesson_count=len(lessons),
        completed_lesson_count=completed_count,
        completion_rate=round(completed_count / len(lessons), 4) if lessons else 0.0,
        lessons=[
            ClassroomStudentLessonDetail(
                lesson_id=lesson["id"],
                title=lesson["title"],
                stage=lesson["stage"],
                completed=lesson["id"] in completed_at_by_lesson,
                completed_at=completed_at_by_lesson.get(lesson["id"]),
            )
            for lesson in lessons
        ],
    )


@router.get(
    "/api/v1/teacher/classrooms/{classroom_id}/learning/trend",
    response_model=list[ClassroomDailyLearningProgress],
)
def read_classroom_learning_trend(
    classroom_id: UUID,
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
    db: Annotated[Session, Depends(get_db)],
    days: Annotated[int, Query(ge=7, le=90)] = 30,
) -> list[ClassroomDailyLearningProgress]:
    """Return a bounded UTC daily trend for active students in an owned classroom."""
    classroom = db.get(Classroom, classroom_id)
    if classroom is None or (actor.role != "admin" and classroom.teacher_id != actor.id):
        raise HTTPException(status_code=404, detail="Classroom not found.")

    now = datetime.now(UTC)
    today = now.date()
    start_day = today - timedelta(days=days - 1)
    start_at = datetime.combine(start_day, datetime.min.time(), tzinfo=UTC)
    end_at = now
    active_student_ids = (
        select(ClassroomMembership.student_id)
        .join(User, User.id == ClassroomMembership.student_id)
        .where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.status == "active",
            User.role == "student",
            User.is_active.is_(True),
        )
    )
    assignment_ids = select(Assignment.id).where(Assignment.classroom_id == classroom.id)
    pending_statuses = ("queued", "compiling", "judging")
    terminal_statuses = (
        "accepted",
        "wrong_answer",
        "time_limit_exceeded",
        "memory_limit_exceeded",
        "runtime_error",
        "compile_error",
    )
    day_expression = func.date(Submission.created_at)
    rows = db.execute(
        select(
            day_expression.label("day"),
            func.count(Submission.id).label("total"),
            func.sum(case((Submission.status.in_(terminal_statuses), 1), else_=0)).label(
                "completed"
            ),
            func.sum(case((Submission.status == "accepted", 1), else_=0)).label("accepted"),
            func.sum(
                case((Submission.status.in_(set(terminal_statuses) - {"accepted"}), 1), else_=0)
            ).label("failed"),
            func.sum(case((Submission.status.in_(pending_statuses), 1), else_=0)).label("pending"),
            func.sum(case((Submission.status == "system_error", 1), else_=0)).label(
                "system_errors"
            ),
            func.count(func.distinct(Submission.user_id)).label("active_students"),
        )
        .where(
            Submission.user_id.in_(active_student_ids),
            Submission.assignment_id.in_(assignment_ids),
            Submission.created_at >= start_at,
            Submission.created_at < end_at,
        )
        .group_by(day_expression)
        .order_by(day_expression)
    ).all()
    by_day = {
        row.day.isoformat() if hasattr(row.day, "isoformat") else str(row.day): row for row in rows
    }
    result: list[ClassroomDailyLearningProgress] = []
    for offset in range(days):
        current_day = start_day + timedelta(days=offset)
        row = by_day.get(current_day.isoformat())
        result.append(
            ClassroomDailyLearningProgress(
                day=current_day,
                total_submissions=int(row.total or 0) if row else 0,
                completed_submissions=int(row.completed or 0) if row else 0,
                accepted_submissions=int(row.accepted or 0) if row else 0,
                failed_submissions=int(row.failed or 0) if row else 0,
                pending_submissions=int(row.pending or 0) if row else 0,
                system_errors=int(row.system_errors or 0) if row else 0,
                active_students=int(row.active_students or 0) if row else 0,
            )
        )
    return result
