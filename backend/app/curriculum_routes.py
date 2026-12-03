"""Authenticated read-only endpoints for the NOI curriculum catalog."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.authorization import get_authenticated_user
from app.curriculum_catalog import (
    SYLLABUS_VERSION,
    get_knowledge_point,
    get_knowledge_points,
    get_stages,
)
from app.models import User

router = APIRouter(prefix="/api/v1/curriculum", tags=["curriculum"])


class CurriculumStage(BaseModel):
    id: str
    title: str
    order: int
    difficulty_range: list[int]
    source_pages: list[int]
    description: str


class KnowledgePoint(BaseModel):
    id: str
    title: str
    domain: str
    difficulty: int
    source_page: int
    summary: str
    status: str


@router.get("/stages")
def list_stages(
    _user: Annotated[User, Depends(get_authenticated_user)],
) -> dict:
    stages = get_stages()
    points = get_knowledge_points()
    counts = {
        stage["id"]: sum(point["id"].startswith(f'{stage["id"]}.') for point in points)
        for stage in stages
    }
    return {
        "syllabus_version": SYLLABUS_VERSION,
        "stages": [
            {**stage, "knowledge_point_count": counts[stage["id"]]}
            for stage in stages
        ],
    }


@router.get("/knowledge-points")
def list_knowledge_points(
    _user: Annotated[User, Depends(get_authenticated_user)],
    stage: Literal["beginner", "intermediate", "noi"] | None = Query(default=None),
) -> dict:
    return {
        "syllabus_version": SYLLABUS_VERSION,
        "stage": stage,
        "items": get_knowledge_points(stage),
    }


@router.get("/knowledge-points/{point_id}", response_model=KnowledgePoint)
def read_knowledge_point(
    point_id: str,
    _user: Annotated[User, Depends(get_authenticated_user)],
) -> dict:
    point = get_knowledge_point(point_id)
    if point is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge point not found.",
        )
    return point
