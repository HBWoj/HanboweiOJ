"""Auditable student lesson-hour accounts and package grants.

All balance units are integer minutes; presentation layers may display hours.
"""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.db import get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    LessonHourAccount,
    LessonHourLedger,
    LessonHourPackage,
)
from app.models import User

router = APIRouter(tags=["lesson-hours"])
LESSON_HOUR_UNIT = "minute"


class LessonHourPackageCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    units: int = Field(gt=0, le=100_000)
    source_type: str = Field(default="purchase_record", pattern="^(purchase_record|gift|adjustment)$")
    note: str = Field(default="", max_length=500)
    expires_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=100)


def _visible_student(db: Session, actor: User, student_id: UUID) -> User:
    student = db.get(User, student_id)
    if student is None or student.role != "student":
        raise HTTPException(status_code=404, detail="Student not found.")
    if actor.role == "admin" or actor.id == student.id:
        return student
    if actor.role == "teacher":
        owns_membership = db.scalar(
            select(ClassroomMembership.id)
            .join(Classroom, Classroom.id == ClassroomMembership.classroom_id)
            .where(
                Classroom.teacher_id == actor.id,
                ClassroomMembership.student_id == student.id,
                ClassroomMembership.status == "active",
                Classroom.status == "active",
            )
            .limit(1)
        )
        if owns_membership is not None:
            return student
    raise HTTPException(status_code=404, detail="Student not found.")


@router.post(
    "/api/v1/admin/students/{student_id}/lesson-hour-packages",
    status_code=status.HTTP_201_CREATED,
)
def grant_lesson_hour_package(
    student_id: UUID,
    payload: LessonHourPackageCreate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin"))],
) -> dict:
    _require_origin_and_csrf(request)
    student = db.get(User, student_id)
    if student is None or student.role != "student" or not student.is_active:
        raise HTTPException(status_code=404, detail="Student not found.")
    if payload.expires_at is not None and payload.expires_at.utcoffset() is None:
        raise HTTPException(status_code=422, detail="Expiration time must include a timezone.")

    existing = db.scalar(
        select(LessonHourLedger).where(LessonHourLedger.idempotency_key == payload.idempotency_key)
    )
    if existing is not None:
        if (
            existing.actor_id != actor.id
            or existing.delta_units != payload.units
            or db.scalar(
                select(LessonHourAccount.student_id).where(
                    LessonHourAccount.id == existing.account_id
                )
            ) != student.id
        ):
            raise HTTPException(status_code=409, detail="Idempotency key was already used.")
        return {
            "account_id": str(existing.account_id),
            "package_id": str(existing.package_id),
            "balance_units": existing.balance_after_units,
            "unit": LESSON_HOUR_UNIT,
            "replayed": True,
        }

    account = db.scalar(
        select(LessonHourAccount)
        .where(LessonHourAccount.student_id == student.id)
        .with_for_update()
    )
    if account is None:
        account = LessonHourAccount(student_id=student.id, balance_units=0)
        db.add(account)
        db.flush()

    before = account.balance_units
    after = before + payload.units
    package = LessonHourPackage(
        account_id=account.id,
        title=payload.title,
        total_units=payload.units,
        source_type=payload.source_type,
        note=payload.note,
        expires_at=payload.expires_at,
        created_by=actor.id,
    )
    db.add(package)
    db.flush()
    ledger = LessonHourLedger(
        account_id=account.id,
        package_id=package.id,
        delta_units=payload.units,
        balance_before_units=before,
        balance_after_units=after,
        entry_type=payload.source_type,
        reason=payload.note or payload.title,
        idempotency_key=payload.idempotency_key,
        actor_id=actor.id,
    )
    account.balance_units = after
    db.add(ledger)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate lesson-hour request.") from exc
    db.refresh(account)
    return {
        "account_id": str(account.id),
        "package_id": str(package.id),
        "balance_units": account.balance_units,
        "unit": LESSON_HOUR_UNIT,
        "replayed": False,
    }


@router.get("/api/v1/students/{student_id}/lesson-hours")
def get_student_lesson_hours(
    student_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    student = _visible_student(db, actor, student_id)
    account = db.scalar(
        select(LessonHourAccount).where(LessonHourAccount.student_id == student.id)
    )
    if account is None:
        return {"student_id": str(student.id), "account_id": None, "balance_units": 0,
                "unit": LESSON_HOUR_UNIT,
                "packages": [], "ledger": []}

    packages = list(
        db.scalars(
            select(LessonHourPackage)
            .where(LessonHourPackage.account_id == account.id)
            .order_by(LessonHourPackage.created_at.desc())
        )
    )
    ledger = list(
        db.scalars(
            select(LessonHourLedger)
            .where(LessonHourLedger.account_id == account.id)
            .order_by(LessonHourLedger.created_at.desc(), LessonHourLedger.id.desc())
            .limit(100)
        )
    )
    return {
        "student_id": str(student.id),
        "account_id": str(account.id),
        "balance_units": account.balance_units,
        "unit": LESSON_HOUR_UNIT,
        "packages": [
            {"id": str(item.id), "title": item.title, "total_units": item.total_units,
             "source_type": item.source_type, "expires_at": item.expires_at}
            for item in packages
        ],
        "ledger": [
            {"id": str(item.id), "delta_units": item.delta_units,
             "balance_before_units": item.balance_before_units,
             "balance_after_units": item.balance_after_units,
             "entry_type": item.entry_type, "reason": item.reason,
             "created_at": item.created_at}
            for item in ledger
        ],
    }
