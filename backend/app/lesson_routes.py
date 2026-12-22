"""Authenticated curriculum lesson content and per-user progress endpoints."""

from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user
from app.db import get_db
from app.domain_models import LessonProgress, Problem, ProblemVersion
from app.lesson_content import get_lesson, list_lessons
from app.models import User

router = APIRouter(prefix="/api/v1/lessons", tags=["lessons"])


@router.get("")
def read_lessons(
    _user: Annotated[User, Depends(get_authenticated_user)],
    stage: Literal["beginner", "intermediate", "noi"] | None = Query(default=None),
) -> dict:
    return {"items": list_lessons(stage)}


@router.get("/{lesson_id}")
def read_lesson(
    lesson_id: str,
    _user: Annotated[User, Depends(get_authenticated_user)],
) -> dict:
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found.",
        )
    return lesson


class LessonProblemResponse(BaseModel):
    id: str
    slug: str
    title: str
    difficulty: str | None
    tags: list[str]


@router.get("/{lesson_id}/problems", response_model=list[LessonProblemResponse])
def read_lesson_problems(
    lesson_id: str,
    _user: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[LessonProblemResponse]:
    """List published problems explicitly mapped to this lesson's syllabus point."""
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    knowledge_point_id = lesson.get("knowledge_point_id")
    if not knowledge_point_id:
        return []

    latest_published_versions = (
        select(
            ProblemVersion.problem_id.label("problem_id"),
            func.max(ProblemVersion.version).label("latest_version"),
        )
        .where(ProblemVersion.status == "published")
        .group_by(ProblemVersion.problem_id)
        .subquery()
    )
    rows = db.execute(
        select(
            Problem.id,
            Problem.slug,
            Problem.title,
            ProblemVersion.difficulty,
            ProblemVersion.tags,
            ProblemVersion.knowledge_point_ids,
        )
        .join(ProblemVersion, ProblemVersion.problem_id == Problem.id)
        .join(
            latest_published_versions,
            (latest_published_versions.c.problem_id == ProblemVersion.problem_id)
            & (latest_published_versions.c.latest_version == ProblemVersion.version),
        )
        .where(
            Problem.status == "published",
            ProblemVersion.status == "published",
        )
        .order_by(Problem.title, Problem.slug, Problem.id)
    ).all()

    return [
        LessonProblemResponse(
            id=str(problem_id),
            slug=slug,
            title=title,
            difficulty=difficulty,
            tags=tags or [],
        )
        for problem_id, slug, title, difficulty, tags, knowledge_point_ids in rows
        if knowledge_point_id in (knowledge_point_ids or [])
    ]


class LessonProgressResponse(BaseModel):
    lesson_id: str
    completed_at: datetime


@router.get("/me/progress", response_model=list[LessonProgressResponse])
def read_lesson_progress(
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[LessonProgressResponse]:
    """Return only the authenticated user's lesson completion records."""
    rows = db.execute(
        select(LessonProgress.lesson_id, LessonProgress.completed_at)
        .where(LessonProgress.user_id == actor.id)
        .order_by(LessonProgress.completed_at.desc(), LessonProgress.lesson_id)
    ).all()
    return [
        LessonProgressResponse(lesson_id=row.lesson_id, completed_at=row.completed_at)
        for row in rows
    ]


@router.put("/{lesson_id}/progress", response_model=LessonProgressResponse)
def mark_lesson_completed(
    lesson_id: str,
    request: Request,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> LessonProgressResponse:
    """Idempotently mark an existing published lesson as completed."""
    _require_origin_and_csrf(request)
    if get_lesson(lesson_id) is None:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    record = db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == actor.id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    if record is None:
        record = LessonProgress(user_id=actor.id, lesson_id=lesson_id)
        db.add(record)
        try:
            db.commit()
        except IntegrityError:
            # A repeated request may race on the unique user/lesson constraint.
            db.rollback()
            record = db.scalar(
                select(LessonProgress).where(
                    LessonProgress.user_id == actor.id,
                    LessonProgress.lesson_id == lesson_id,
                )
            )
            if record is None:
                raise
        else:
            db.refresh(record)
    return LessonProgressResponse(lesson_id=record.lesson_id, completed_at=record.completed_at)


@router.delete("/{lesson_id}/progress", status_code=status.HTTP_204_NO_CONTENT)
def reset_lesson_progress(
    lesson_id: str,
    request: Request,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Remove only the authenticated user's completion marker."""
    _require_origin_and_csrf(request)
    record = db.scalar(
        select(LessonProgress).where(
            LessonProgress.user_id == actor.id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    if record is not None:
        db.delete(record)
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
