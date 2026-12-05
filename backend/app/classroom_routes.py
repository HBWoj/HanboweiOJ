"""Classroom and assignment APIs with explicit teacher ownership checks."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.db import get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    Problem,
    ProblemVersion,
    Submission,
)
from app.models import User

router = APIRouter(tags=["classrooms", "assignments"])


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
    results = []
    for classroom in db.scalars(query.order_by(Classroom.created_at.desc())):
        count = (
            db.scalar(
                select(func.count())
                .select_from(ClassroomMembership)
                .where(
                    ClassroomMembership.classroom_id == classroom.id,
                    ClassroomMembership.status == "active",
                )
            )
            or 0
        )
        results.append(
            ClassroomSummary(
                id=classroom.id,
                name=classroom.name,
                teacher_id=classroom.teacher_id,
                status=classroom.status,
                student_count=count,
            )
        )
    return results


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
    student = db.get(User, payload.student_id)
    if student is None or student.role != "student" or not student.is_active:
        raise HTTPException(status_code=404, detail="Student not found.")

    membership = db.scalar(
        select(ClassroomMembership).where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.student_id == student.id,
        )
    )
    if membership is not None:
        if membership.status == "active":
            raise HTTPException(status_code=409, detail="Student is already in this class.")
        membership.status = "active"
        membership.joined_at = func.now()
    else:
        membership = ClassroomMembership(
            classroom_id=classroom.id,
            student_id=student.id,
            status="active",
        )
        db.add(membership)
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
    if (
        classroom is None
        or (actor.role != "admin" and classroom.teacher_id != actor.id)
    ):
        raise HTTPException(status_code=404, detail="Assignment not found.")
    assignment = db.get(Assignment, assignment_id)
    if assignment is None or assignment.classroom_id != classroom.id:
        raise HTTPException(status_code=404, detail="Assignment not found.")

    students = db.scalars(
        select(User)
        .join(ClassroomMembership, ClassroomMembership.student_id == User.id)
        .where(
            ClassroomMembership.classroom_id == classroom.id,
            ClassroomMembership.status == "active",
            User.role == "student",
            User.is_active.is_(True),
        )
        .order_by(User.display_name, User.username)
    ).all()
    submissions = db.scalars(
        select(Submission)
        .where(Submission.assignment_id == assignment.id)
        .order_by(Submission.created_at)
    ).all()
    by_student: dict[UUID, list[Submission]] = {}
    for submission in submissions:
        by_student.setdefault(submission.user_id, []).append(submission)

    pending_statuses = {"queued", "compiling", "judging"}
    completed_statuses = {
        "accepted",
        "wrong_answer",
        "time_limit_exceeded",
        "memory_limit_exceeded",
        "runtime_error",
        "compile_error",
    }
    results = []
    for student in students:
        attempts = by_student.get(student.id, [])
        latest = attempts[-1] if attempts else None
        completed = [item for item in attempts if item.status in completed_statuses]
        results.append(
            AssignmentStudentProgress(
                student_id=student.id,
                username=student.username,
                display_name=student.display_name,
                submission_count=len(attempts),
                latest_status=latest.status if latest is not None else None,
                latest_score=latest.score if latest is not None else None,
                latest_submitted_at=latest.created_at if latest is not None else None,
                best_score=max((item.score for item in completed), default=None),
                accepted=any(item.status == "accepted" for item in completed),
                pending=any(item.status in pending_statuses for item in attempts),
                system_error_count=sum(item.status == "system_error" for item in attempts),
            )
        )
    return results
