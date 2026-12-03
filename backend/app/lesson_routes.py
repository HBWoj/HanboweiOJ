"""Authenticated read-only endpoints for published curriculum lessons."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.authorization import get_authenticated_user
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
