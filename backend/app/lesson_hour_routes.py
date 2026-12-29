"""Auditable student lesson-hour accounts and package grants.

All balance units are integer minutes; presentation layers may display hours.
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_routes import _require_origin_and_csrf
from app.authorization import get_authenticated_user, require_roles
from app.db import get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    LessonAttendance,
    LessonHourAccount,
    LessonHourAccountReconciliation,
    LessonHourLedger,
    LessonHourLedgerAllocation,
    LessonHourPackage,
    LessonHourPackageBalance,
    LessonSession,
)
from app.models import User

router = APIRouter(tags=["lesson-hours"])
LESSON_HOUR_UNIT = "minute"


class LessonHourPackageCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    units: int = Field(gt=0, le=100_000)
    source_type: str = Field(
        default="purchase_record", pattern="^(purchase_record|gift|adjustment)$"
    )
    note: str = Field(default="", max_length=500)
    expires_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=100)


class AttendanceReversal(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class LessonHourReconciliationRequest(BaseModel):
    verified_balance_units: int = Field(ge=0)
    reason: str = Field(min_length=10, max_length=1000)

    @field_validator("reason")
    @classmethod
    def normalize_reason(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 10:
            raise ValueError("Reconciliation reason must contain at least 10 non-space characters.")
        return normalized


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


def _settle_expired_packages(
    db: Session, account: LessonHourAccount, actor: User, now: datetime | None = None
) -> int:
    """Settle every expired package in one account-locked, append-only transaction."""
    settled_at = now or datetime.now(UTC)
    rows = list(
        db.execute(
            select(LessonHourPackageBalance, LessonHourPackage)
            .join(LessonHourPackage, LessonHourPackage.id == LessonHourPackageBalance.package_id)
            .where(LessonHourPackage.account_id == account.id)
            .order_by(LessonHourPackage.id)
            .with_for_update()
        ).all()
    )
    if sum(balance.remaining_units for balance, _package in rows) != account.balance_units:
        raise HTTPException(
            status_code=409,
            detail="Package balances do not reconcile with the account balance.",
        )

    settled_units = 0
    for package_balance, package in rows:
        expiry = package.expires_at
        # SQLite test databases return timezone-aware columns as naive UTC values;
        # PostgreSQL preserves the timezone. Normalize only the former for comparison.
        if expiry is not None and expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=UTC)
        if package_balance.remaining_units <= 0 or expiry is None or expiry > settled_at:
            continue
        expired_units = package_balance.remaining_units
        before = account.balance_units
        after = before - expired_units
        if after < 0:
            raise HTTPException(status_code=409, detail="Expired package balance is inconsistent.")
        ledger = LessonHourLedger(
            account_id=account.id,
            package_id=package.id,
            delta_units=-expired_units,
            balance_before_units=before,
            balance_after_units=after,
            entry_type="expiry",
            reason=f"课时包到期核销：{package.title}",
            idempotency_key=f"expiry:{package.id}",
            actor_id=actor.id,
        )
        db.add(ledger)
        db.flush()
        db.add(
            LessonHourLedgerAllocation(
                ledger_id=ledger.id,
                package_id=package.id,
                delta_units=-expired_units,
            )
        )
        package_balance.remaining_units = 0
        account.balance_units = after
        settled_units += expired_units
    db.flush()
    return settled_units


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
    if payload.expires_at is not None and (
        payload.expires_at.tzinfo is None or payload.expires_at <= datetime.now(UTC)
    ):
        raise HTTPException(
            status_code=422,
            detail="Package expiry must be a future timezone-aware timestamp.",
        )
    student = db.get(User, student_id)
    if student is None or student.role != "student" or not student.is_active:
        raise HTTPException(status_code=404, detail="Student not found.")

    # Serialize grants for this student before checking the idempotency key.
    # This also protects first-time account creation when two identical requests
    # arrive concurrently and no account row exists yet.
    db.scalar(select(User.id).where(User.id == student.id).with_for_update())

    existing = db.scalar(
        select(LessonHourLedger).where(LessonHourLedger.idempotency_key == payload.idempotency_key)
    )
    if existing is not None:
        existing_package = (
            db.get(LessonHourPackage, existing.package_id) if existing.package_id else None
        )
        existing_expiry = existing_package.expires_at if existing_package else None
        if existing_expiry is not None and existing_expiry.tzinfo is None:
            existing_expiry = existing_expiry.replace(tzinfo=UTC)
        if (
            existing.actor_id != actor.id
            or existing.delta_units != payload.units
            or existing.entry_type != payload.source_type
            or existing_package is None
            or existing_package.title != payload.title
            or existing_package.total_units != payload.units
            or existing_package.source_type != payload.source_type
            or existing_package.note != payload.note
            or existing_expiry != payload.expires_at
            or db.scalar(
                select(LessonHourAccount.student_id).where(
                    LessonHourAccount.id == existing.account_id
                )
            )
            != student.id
        ):
            raise HTTPException(status_code=409, detail="Idempotency key was already used.")
        current_balance = db.scalar(
            select(LessonHourAccount.balance_units).where(
                LessonHourAccount.id == existing.account_id
            )
        )
        return {
            "account_id": str(existing.account_id),
            "package_id": str(existing.package_id),
            "balance_units": current_balance,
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
    db.add(LessonHourPackageBalance(package_id=package.id, remaining_units=payload.units))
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
    db.flush()
    db.add(
        LessonHourLedgerAllocation(
            ledger_id=ledger.id,
            package_id=package.id,
            delta_units=payload.units,
        )
    )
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


@router.post("/api/v1/admin/students/{student_id}/lesson-hour-reconciliation")
def reconcile_legacy_lesson_hours(
    student_id: UUID,
    payload: LessonHourReconciliationRequest,
    request: Request,
    actor: Annotated[User, Depends(require_roles("admin"))],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    _require_origin_and_csrf(request)
    account = db.scalar(
        select(LessonHourAccount)
        .where(LessonHourAccount.student_id == student_id)
        .with_for_update()
    )
    if account is None:
        raise HTTPException(status_code=404, detail="Lesson-hour account not found.")
    if not account.legacy_reconciliation_required:
        raise HTTPException(
            status_code=409, detail="This account does not require legacy reconciliation."
        )
    if payload.verified_balance_units != account.balance_units:
        raise HTTPException(
            status_code=409,
            detail="Verified balance must match the locked account balance; refresh and reconcile the records.",
        )
    package_balance_units = db.scalar(
        select(func.coalesce(func.sum(LessonHourPackageBalance.remaining_units), 0))
        .join(LessonHourPackage, LessonHourPackage.id == LessonHourPackageBalance.package_id)
        .where(LessonHourPackage.account_id == account.id)
    )
    if package_balance_units != account.balance_units:
        raise HTTPException(
            status_code=409,
            detail="Package balances do not reconcile; this account requires manual investigation.",
        )
    ledger_balance_units = db.scalar(
        select(func.coalesce(func.sum(LessonHourLedger.delta_units), 0)).where(
            LessonHourLedger.account_id == account.id
        )
    )
    audit = LessonHourAccountReconciliation(
        account_id=account.id,
        verified_balance_units=payload.verified_balance_units,
        ledger_balance_units=ledger_balance_units,
        package_balance_units=package_balance_units,
        reason=payload.reason,
        actor_id=actor.id,
    )
    db.add(audit)
    account.legacy_reconciliation_required = False
    db.commit()
    return {
        "account_id": str(account.id),
        "legacy_reconciliation_required": False,
        "verified_balance_units": payload.verified_balance_units,
        "ledger_balance_units": ledger_balance_units,
        "package_balance_units": package_balance_units,
        "reconciliation_id": str(audit.id),
    }


@router.get("/api/v1/students/{student_id}/lesson-hours")
def get_student_lesson_hours(
    student_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    student = _visible_student(db, actor, student_id)
    account = db.scalar(select(LessonHourAccount).where(LessonHourAccount.student_id == student.id))
    if account is None:
        return {
            "student_id": str(student.id),
            "account_id": None,
            "balance_units": 0,
            "available_balance_units": 0,
            "expired_pending_units": 0,
            "legacy_reconciliation_required": False,
            "unit": LESSON_HOUR_UNIT,
            "packages": [],
            "ledger": [],
        }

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
    package_balance_rows = (
        db.execute(
            select(LessonHourPackageBalance, LessonHourPackage)
            .join(LessonHourPackage, LessonHourPackage.id == LessonHourPackageBalance.package_id)
            .where(LessonHourPackage.account_id == account.id)
        ).all()
        if packages
        else []
    )
    now = datetime.now(UTC)
    package_balances = {
        balance.package_id: balance.remaining_units for balance, _package in package_balance_rows
    }
    # Keep balance_units as the ledger-backed account total for API compatibility,
    # but expose the spendable and expired-pending portions separately. A read
    # endpoint must not silently write expiry ledger entries.
    available_balance_units = sum(
        balance.remaining_units
        for balance, package in package_balance_rows
        if package.expires_at is None
        or (
            (
                package.expires_at.replace(tzinfo=UTC)
                if package.expires_at.tzinfo is None
                else package.expires_at
            )
            > now
        )
    )
    expired_balance_units = sum(
        balance.remaining_units
        for balance, package in package_balance_rows
        if package.expires_at is not None
        and (
            package.expires_at.replace(tzinfo=UTC)
            if package.expires_at.tzinfo is None
            else package.expires_at
        )
        <= now
    )
    return {
        "student_id": str(student.id),
        "account_id": str(account.id),
        "balance_units": account.balance_units,
        "available_balance_units": available_balance_units,
        "expired_pending_units": expired_balance_units,
        "legacy_reconciliation_required": account.legacy_reconciliation_required,
        "unit": LESSON_HOUR_UNIT,
        "packages": [
            {
                "id": str(item.id),
                "title": item.title,
                "total_units": item.total_units,
                "source_type": item.source_type,
                "expires_at": item.expires_at,
                "remaining_units": package_balances.get(item.id, 0),
            }
            for item in packages
        ],
        "ledger": [
            {
                "id": str(item.id),
                "delta_units": item.delta_units,
                "balance_before_units": item.balance_before_units,
                "balance_after_units": item.balance_after_units,
                "entry_type": item.entry_type,
                "reason": item.reason,
                "created_at": item.created_at,
            }
            for item in ledger
        ],
    }


class LessonSessionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    starts_at: datetime
    ends_at: datetime
    unit_cost_minutes: int = Field(gt=0, le=600)


class LessonSessionCancellation(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class AttendanceUpdate(BaseModel):
    status: str = Field(pattern="^(attended|excused|absent|cancelled)$")


def _authorized_classroom(db: Session, actor: User, classroom_id: UUID) -> Classroom:
    classroom = db.get(Classroom, classroom_id)
    if (
        classroom is None
        or classroom.status != "active"
        or (actor.role != "admin" and classroom.teacher_id != actor.id)
    ):
        raise HTTPException(status_code=404, detail="Classroom not found.")
    return classroom


@router.post(
    "/api/v1/teacher/classrooms/{classroom_id}/lesson-sessions",
    status_code=status.HTTP_201_CREATED,
)
def create_lesson_session(
    classroom_id: UUID,
    payload: LessonSessionCreate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> dict:
    _require_origin_and_csrf(request)
    classroom = _authorized_classroom(db, actor, classroom_id)
    # Use the same classroom lock as roster changes so attendance snapshots are stable.
    db.scalar(select(Classroom.id).where(Classroom.id == classroom.id).with_for_update())
    if (
        payload.starts_at.tzinfo is None
        or payload.starts_at.utcoffset() is None
        or payload.ends_at.tzinfo is None
        or payload.ends_at.utcoffset() is None
    ):
        raise HTTPException(status_code=422, detail="Session times must include a timezone.")
    if payload.ends_at <= payload.starts_at:
        raise HTTPException(status_code=422, detail="Session end must be after its start.")

    members = list(
        db.scalars(
            select(ClassroomMembership.student_id).where(
                ClassroomMembership.classroom_id == classroom.id,
                ClassroomMembership.status == "active",
            )
        )
    )

    # Lock the teacher and all current students in a stable order. This prevents
    # concurrent scheduling requests from different teachers from double-booking
    # a shared student, while preserving the existing teacher-level guard.
    db.scalar(select(User.id).where(User.id == classroom.teacher_id).with_for_update())
    if members:
        list(
            db.scalars(
                select(User.id).where(User.id.in_(members)).order_by(User.id).with_for_update()
            )
        )

    teacher_conflict = db.scalar(
        select(LessonSession.id)
        .join(Classroom, Classroom.id == LessonSession.classroom_id)
        .where(
            Classroom.teacher_id == classroom.teacher_id,
            Classroom.status == "active",
            LessonSession.status == "scheduled",
            LessonSession.starts_at < payload.ends_at,
            LessonSession.ends_at > payload.starts_at,
        )
        .limit(1)
    )
    if teacher_conflict is not None:
        raise HTTPException(
            status_code=409, detail="Teacher already has a session in this time range."
        )

    if members:
        student_conflict = db.scalar(
            select(LessonSession.id)
            .join(Classroom, Classroom.id == LessonSession.classroom_id)
            .join(
                ClassroomMembership,
                ClassroomMembership.classroom_id == LessonSession.classroom_id,
            )
            .where(
                Classroom.status == "active",
                ClassroomMembership.student_id.in_(members),
                ClassroomMembership.status == "active",
                LessonSession.classroom_id != classroom.id,
                LessonSession.status == "scheduled",
                LessonSession.starts_at < payload.ends_at,
                LessonSession.ends_at > payload.starts_at,
            )
            .limit(1)
        )
        if student_conflict is not None:
            raise HTTPException(
                status_code=409,
                detail="A student already has a lesson session in this time range.",
            )

    session = LessonSession(
        classroom_id=classroom.id,
        title=payload.title,
        starts_at=payload.starts_at.astimezone(UTC),
        ends_at=payload.ends_at.astimezone(UTC),
        unit_cost_minutes=payload.unit_cost_minutes,
        created_by=actor.id,
    )
    db.add(session)
    db.flush()
    db.add_all(
        [
            LessonAttendance(session_id=session.id, student_id=student_id, status="pending")
            for student_id in members
        ]
    )
    db.commit()
    return {
        "id": str(session.id),
        "classroom_id": str(classroom.id),
        "title": session.title,
        "starts_at": session.starts_at,
        "ends_at": session.ends_at,
        "unit_cost_minutes": session.unit_cost_minutes,
        "attendance_count": len(members),
    }


@router.get("/api/v1/teacher/classrooms/{classroom_id}/lesson-sessions")
def list_lesson_sessions(
    classroom_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[dict]:
    classroom = _authorized_classroom(db, actor, classroom_id)
    sessions = list(
        db.scalars(
            select(LessonSession)
            .where(LessonSession.classroom_id == classroom.id)
            .order_by(LessonSession.starts_at.desc(), LessonSession.id.desc())
        )
    )
    session_ids = [session.id for session in sessions]
    attendance_by_session: dict[UUID, list[dict]] = {session_id: [] for session_id in session_ids}
    if session_ids:
        attendance_rows = db.execute(
            select(LessonAttendance, User.display_name, User.username)
            .join(User, User.id == LessonAttendance.student_id)
            .where(LessonAttendance.session_id.in_(session_ids))
            .order_by(
                LessonAttendance.session_id,
                User.display_name,
                User.username,
                LessonAttendance.id,
            )
        ).all()
        for item, display_name, username in attendance_rows:
            attendance_by_session[item.session_id].append(
                {
                    "id": str(item.id),
                    "student_id": str(item.student_id),
                    "display_name": display_name,
                    "username": username,
                    "status": item.status,
                    "consumed": item.ledger_id is not None and item.reversal_ledger_id is None,
                    "reversed": item.reversal_ledger_id is not None,
                }
            )

    return [
        {
            "id": str(session.id),
            "title": session.title,
            "starts_at": session.starts_at,
            "ends_at": session.ends_at,
            "unit_cost_minutes": session.unit_cost_minutes,
            "status": session.status,
            "cancellation_reason": session.cancellation_reason,
            "cancelled_at": session.cancelled_at,
            "attendance": attendance_by_session[session.id],
        }
        for session in sessions
    ]


@router.post("/api/v1/teacher/lesson-sessions/{session_id}/cancel")
def cancel_lesson_session(
    session_id: UUID,
    payload: LessonSessionCancellation,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> dict:
    """Cancel a scheduled session without silently changing consumed lesson-hour history."""
    _require_origin_and_csrf(request)
    session = db.scalar(
        select(LessonSession).where(LessonSession.id == session_id).with_for_update()
    )
    if session is None:
        raise HTTPException(status_code=404, detail="Lesson session not found.")
    _authorized_classroom(db, actor, session.classroom_id)

    if session.status == "cancelled":
        return {
            "session_id": str(session.id),
            "status": session.status,
            "cancellation_reason": session.cancellation_reason,
            "cancelled_at": session.cancelled_at,
            "replayed": True,
        }
    if session.status != "scheduled":
        raise HTTPException(status_code=409, detail="Only scheduled sessions can be cancelled.")

    attendance_rows = list(
        db.scalars(
            select(LessonAttendance)
            .where(LessonAttendance.session_id == session.id)
            .order_by(LessonAttendance.id)
            .with_for_update()
        )
    )
    if any(
        attendance.ledger_id is not None and attendance.reversal_ledger_id is None
        for attendance in attendance_rows
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "This session has consumed lesson hours. An administrator must reverse "
                "each consumed attendance before the session can be cancelled."
            ),
        )

    now = datetime.now(UTC)
    for attendance in attendance_rows:
        if attendance.status == "pending":
            attendance.status = "cancelled"
            attendance.confirmed_by = actor.id
            attendance.confirmed_at = now

    session.status = "cancelled"
    session.cancellation_reason = payload.reason
    session.cancelled_by = actor.id
    session.cancelled_at = now
    db.commit()
    return {
        "session_id": str(session.id),
        "status": session.status,
        "cancellation_reason": session.cancellation_reason,
        "cancelled_at": session.cancelled_at,
        "replayed": False,
    }


@router.post("/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student_id}")
def update_lesson_attendance(
    session_id: UUID,
    student_id: UUID,
    payload: AttendanceUpdate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> dict:
    _require_origin_and_csrf(request)
    session = db.scalar(
        select(LessonSession)
        .join(Classroom, Classroom.id == LessonSession.classroom_id)
        .where(LessonSession.id == session_id)
        .with_for_update()
    )
    if session is None or session.status == "cancelled":
        raise HTTPException(status_code=404, detail="Lesson session not found.")
    _authorized_classroom(db, actor, session.classroom_id)

    attendance = db.scalar(
        select(LessonAttendance)
        .where(
            LessonAttendance.session_id == session.id,
            LessonAttendance.student_id == student_id,
        )
        .with_for_update()
    )
    if attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found.")

    if attendance.ledger_id is not None:
        if payload.status == "attended" and attendance.status == "attended":
            return {
                "attendance_id": str(attendance.id),
                "status": attendance.status,
                "consumed_minutes": session.unit_cost_minutes,
                "balance_units": db.scalar(
                    select(LessonHourAccount.balance_units).where(
                        LessonHourAccount.student_id == student_id
                    )
                ),
                "replayed": True,
            }
        raise HTTPException(
            status_code=409,
            detail=(
                "This attendance has already consumed lesson hours; "
                "use a compensating ledger entry to correct it."
            ),
        )

    if payload.status == "attended":
        account = db.scalar(
            select(LessonHourAccount)
            .where(LessonHourAccount.student_id == student_id)
            .with_for_update()
        )
        if account is None:
            raise HTTPException(status_code=409, detail="Insufficient lesson-hour balance.")
        if account.legacy_reconciliation_required:
            raise HTTPException(
                status_code=409,
                detail="Legacy lesson-hour balance requires administrator reconciliation before consumption.",
            )
        settled = _settle_expired_packages(db, account, actor)
        if settled:
            # Expiry is a contractual balance event and must persist even when the
            # attendance attempt below is rejected for insufficient remaining hours.
            db.commit()
            account = db.scalar(
                select(LessonHourAccount)
                .where(LessonHourAccount.id == account.id)
                .with_for_update()
            )
        if account is None or account.balance_units < session.unit_cost_minutes:
            raise HTTPException(status_code=409, detail="Insufficient lesson-hour balance.")
        before = account.balance_units
        after = before - session.unit_cost_minutes
        package_rows = list(
            db.execute(
                select(LessonHourPackageBalance, LessonHourPackage)
                .join(
                    LessonHourPackage, LessonHourPackage.id == LessonHourPackageBalance.package_id
                )
                .where(
                    LessonHourPackage.account_id == account.id,
                    LessonHourPackageBalance.remaining_units > 0,
                    or_(
                        LessonHourPackage.expires_at.is_(None),
                        LessonHourPackage.expires_at > datetime.now(UTC),
                    ),
                )
                .order_by(
                    case((LessonHourPackage.expires_at.is_(None), 1), else_=0),
                    LessonHourPackage.expires_at,
                    LessonHourPackage.created_at,
                    LessonHourPackage.id,
                )
                .with_for_update()
            ).all()
        )
        available_by_package = sum(balance.remaining_units for balance, _package in package_rows)
        if available_by_package != account.balance_units:
            raise HTTPException(
                status_code=409,
                detail="Package balances do not reconcile with the account balance.",
            )
        remaining_to_allocate = session.unit_cost_minutes
        allocations_to_write = []
        for package_balance, package in package_rows:
            if remaining_to_allocate == 0:
                break
            allocated = min(package_balance.remaining_units, remaining_to_allocate)
            if allocated:
                package_balance.remaining_units -= allocated
                allocations_to_write.append((package.id, allocated))
                remaining_to_allocate -= allocated
        if remaining_to_allocate:
            raise HTTPException(status_code=409, detail="Insufficient allocatable package balance.")
        ledger = LessonHourLedger(
            account_id=account.id,
            delta_units=-session.unit_cost_minutes,
            balance_before_units=before,
            balance_after_units=after,
            entry_type="consumption",
            reason=f"课次消课：{session.title}",
            idempotency_key=f"attendance:{attendance.id}",
            actor_id=actor.id,
        )
        db.add(ledger)
        db.flush()
        db.add_all(
            [
                LessonHourLedgerAllocation(
                    ledger_id=ledger.id,
                    package_id=package_id,
                    delta_units=-allocated,
                )
                for package_id, allocated in allocations_to_write
            ]
        )
        account.balance_units = after
        attendance.ledger_id = ledger.id
        attendance.status = "attended"
        attendance.confirmed_by = actor.id
        attendance.confirmed_at = datetime.now(UTC)
        db.commit()
        return {
            "attendance_id": str(attendance.id),
            "status": attendance.status,
            "consumed_minutes": session.unit_cost_minutes,
            "balance_units": after,
            "replayed": False,
        }

    attendance.status = payload.status
    attendance.confirmed_by = actor.id
    attendance.confirmed_at = datetime.now(UTC)
    db.commit()
    return {
        "attendance_id": str(attendance.id),
        "status": attendance.status,
        "consumed_minutes": 0,
        "replayed": False,
    }


@router.post("/api/v1/admin/lesson-attendance/{attendance_id}/reverse")
def reverse_lesson_attendance(
    attendance_id: UUID,
    payload: AttendanceReversal,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin"))],
) -> dict:
    """Refund a consumed attendance through an immutable compensating ledger entry."""
    _require_origin_and_csrf(request)
    attendance = db.scalar(
        select(LessonAttendance).where(LessonAttendance.id == attendance_id).with_for_update()
    )
    if attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found.")

    if attendance.reversal_ledger_id is not None:
        reversal = db.get(LessonHourLedger, attendance.reversal_ledger_id)
        account = db.get(LessonHourAccount, reversal.account_id) if reversal else None
        if reversal is None or account is None:
            raise HTTPException(
                status_code=409, detail="Attendance reversal record is inconsistent."
            )
        return {
            "attendance_id": str(attendance.id),
            "status": attendance.status,
            "refunded_minutes": reversal.delta_units,
            "balance_units": account.balance_units,
            "replayed": True,
        }

    if attendance.status != "attended" or attendance.ledger_id is None:
        raise HTTPException(status_code=409, detail="Only consumed attendance can be reversed.")

    original = db.get(LessonHourLedger, attendance.ledger_id)
    if original is None or original.entry_type != "consumption" or original.delta_units >= 0:
        raise HTTPException(status_code=409, detail="Original consumption entry is invalid.")

    account = db.scalar(
        select(LessonHourAccount)
        .where(LessonHourAccount.id == original.account_id)
        .with_for_update()
    )
    if account is None or account.student_id != attendance.student_id:
        raise HTTPException(status_code=409, detail="Lesson-hour account is inconsistent.")

    refund_minutes = -original.delta_units
    before = account.balance_units
    after = before + refund_minutes
    original_allocations = list(
        db.scalars(
            select(LessonHourLedgerAllocation)
            .where(LessonHourLedgerAllocation.ledger_id == original.id)
            .order_by(LessonHourLedgerAllocation.id)
        )
    )
    if original_allocations and (
        any(item.delta_units >= 0 for item in original_allocations)
        or sum(-item.delta_units for item in original_allocations) != refund_minutes
    ):
        raise HTTPException(
            status_code=409, detail="Original package allocations are inconsistent."
        )
    recovery_package = None
    if not original_allocations:
        # Pre-migration consumption cannot be attributed to a historical package.
        # Restore it into a clearly marked, non-expiring recovery package rather than
        # inventing a FIFO source package.
        recovery_package = LessonHourPackage(
            account_id=account.id,
            title="Historical attendance reversal recovery",
            total_units=refund_minutes,
            source_type="reversal_recovery",
            note=f"Legacy consumption reversal for attendance {attendance.id}",
            created_by=actor.id,
        )
        db.add(recovery_package)
        db.flush()
        recovery_balance = LessonHourPackageBalance(
            package_id=recovery_package.id,
            remaining_units=refund_minutes,
        )
        db.add(recovery_balance)
    reversal = LessonHourLedger(
        account_id=account.id,
        package_id=recovery_package.id if recovery_package else None,
        delta_units=refund_minutes,
        balance_before_units=before,
        balance_after_units=after,
        entry_type="reversal",
        reason=payload.reason,
        idempotency_key=f"attendance-reversal:{attendance.id}",
        actor_id=actor.id,
    )
    db.add(reversal)
    db.flush()
    if recovery_package is not None:
        db.add(
            LessonHourLedgerAllocation(
                ledger_id=reversal.id,
                package_id=recovery_package.id,
                delta_units=refund_minutes,
            )
        )
    else:
        for allocation in original_allocations:
            package_balance = db.scalar(
                select(LessonHourPackageBalance)
                .where(LessonHourPackageBalance.package_id == allocation.package_id)
                .with_for_update()
            )
            if package_balance is None:
                raise HTTPException(status_code=409, detail="Original package balance is missing.")
            restored_units = -allocation.delta_units
            package_balance.remaining_units += restored_units
            db.add(
                LessonHourLedgerAllocation(
                    ledger_id=reversal.id,
                    package_id=allocation.package_id,
                    delta_units=restored_units,
                    reverses_allocation_id=allocation.id,
                )
            )
    account.balance_units = after
    # A reversal restores the exact original package allocation. If that package
    # has expired since the original attendance, immediately append its expiry
    # settlement in this same transaction so the refund never becomes spendable.
    _settle_expired_packages(db, account, actor)
    attendance.reversal_ledger_id = reversal.id
    attendance.status = "cancelled"
    attendance.reversed_by = actor.id
    attendance.reversed_at = datetime.now(UTC)
    db.commit()
    return {
        "attendance_id": str(attendance.id),
        "status": attendance.status,
        "refunded_minutes": refund_minutes,
        "balance_units": account.balance_units,
        "replayed": False,
    }


@router.post("/api/v1/admin/students/{student_id}/lesson-hour-expiries/settle")
def settle_student_lesson_hour_expiries(
    student_id: UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[User, Depends(require_roles("admin"))],
) -> dict:
    """Manually settle expired package balances; safe to retry."""
    _require_origin_and_csrf(request)
    account = db.scalar(
        select(LessonHourAccount)
        .where(LessonHourAccount.student_id == student_id)
        .with_for_update()
    )
    if account is None:
        raise HTTPException(status_code=404, detail="Lesson-hour account not found.")
    settled_units = _settle_expired_packages(db, account, actor)
    db.commit()
    db.refresh(account)
    return {
        "student_id": str(student_id),
        "settled_minutes": settled_units,
        "balance_units": account.balance_units,
        "replayed": settled_units == 0,
    }


@router.get("/api/v1/students/{student_id}/lesson-sessions")
def list_student_lesson_sessions(
    student_id: UUID,
    actor: Annotated[User, Depends(get_authenticated_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[dict]:
    student = _visible_student(db, actor, student_id)
    rows = db.execute(
        select(LessonAttendance, LessonSession)
        .join(LessonSession, LessonSession.id == LessonAttendance.session_id)
        .where(LessonAttendance.student_id == student.id)
        .order_by(LessonSession.starts_at.desc())
        .limit(200)
    ).all()
    return [
        {
            "id": str(session.id),
            "title": session.title,
            "starts_at": session.starts_at,
            "ends_at": session.ends_at,
            "status": session.status,
            "cancellation_reason": session.cancellation_reason,
            "cancelled_at": session.cancelled_at,
            "attendance_status": attendance.status,
            "unit_cost_minutes": session.unit_cost_minutes,
            "consumed": (
                attendance.ledger_id is not None and attendance.reversal_ledger_id is None
            ),
            "reversed": attendance.reversal_ledger_id is not None,
        }
        for attendance, session in rows
    ]
