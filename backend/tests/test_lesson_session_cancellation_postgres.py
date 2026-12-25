"""PostgreSQL race coverage for cancellation versus attendance confirmation."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select

from app.authorization import get_authenticated_user
from app.db import SessionLocal, engine, get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    LessonAttendance,
    LessonHourAccount,
    LessonHourLedger,
    LessonHourPackage,
    LessonHourPackageBalance,
    LessonSession,
)
from app.main import app
from app.models import User


@pytest.mark.skipif(
    engine.dialect.name != "postgresql",
    reason="Session row locking must be verified against PostgreSQL, not SQLite.",
)
def test_session_cancellation_and_attendance_confirmation_serialize(monkeypatch):
    """The race must resolve to cancellation or consumption, never both."""
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    suffix = uuid4().hex[:12]
    db = SessionLocal()
    try:
        teacher = User(
            username=f"pgcancelteacher{suffix}",
            display_name="Cancellation race teacher",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username=f"pgcancelstudent{suffix}",
            display_name="Cancellation race student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher, student])
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Cancellation race class")
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add_all([classroom, account])
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        package = LessonHourPackage(
            account_id=account.id,
            title="Cancellation race package",
            total_units=60,
            source_type="gift",
            note="PostgreSQL cancellation race fixture",
            created_by=teacher.id,
        )
        db.add(package)
        db.flush()
        db.add(LessonHourPackageBalance(package_id=package.id, remaining_units=60))
        starts = datetime.now(UTC) + timedelta(days=5)
        lesson = LessonSession(
            classroom_id=classroom.id,
            title="Cancellation race session",
            starts_at=starts,
            ends_at=starts + timedelta(hours=1),
            unit_cost_minutes=30,
            created_by=teacher.id,
        )
        db.add(lesson)
        db.flush()
        attendance = LessonAttendance(
            session_id=lesson.id,
            student_id=student.id,
            status="pending",
        )
        db.add(attendance)
        db.flush()
        teacher_actor = teacher
        student_id = student.id
        session_id = lesson.id
        attendance_id = attendance.id
        account_id = account.id
        db.commit()
    finally:
        db.close()

    def get_test_db():
        session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = get_test_db
    app.dependency_overrides[get_authenticated_user] = lambda: teacher_actor
    clients = [TestClient(app), TestClient(app)]
    try:
        def confirm_attendance():
            return clients[0].post(
                f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student_id}",
                json={"status": "attended"},
            )

        def cancel_session():
            return clients[1].post(
                f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
                json={"reason": "Concurrent cancellation race test."},
            )

        session_lock_barrier = Barrier(2)

        def synchronize_session_lock(conn, cursor, statement, parameters, context, executemany):
            if "lesson_sessions" in statement and "FOR UPDATE" in statement:
                session_lock_barrier.wait(timeout=15)

        event.listen(engine, "before_cursor_execute", synchronize_session_lock)
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                attendance_future = executor.submit(confirm_attendance)
                cancellation_future = executor.submit(cancel_session)
                attendance_response = attendance_future.result()
                cancellation_response = cancellation_future.result()
        finally:
            event.remove(engine, "before_cursor_execute", synchronize_session_lock)

        with SessionLocal() as verify:
            stored_session = verify.get(LessonSession, session_id)
            stored_attendance = verify.get(LessonAttendance, attendance_id)
            stored_account = verify.get(LessonHourAccount, account_id)
            package_balance = verify.scalar(
                select(LessonHourPackageBalance).where(
                    LessonHourPackageBalance.package_id == package.id
                )
            )
            consumption_count = len(
                list(
                    verify.scalars(
                        select(LessonHourLedger).where(
                            LessonHourLedger.account_id == account_id,
                            LessonHourLedger.entry_type == "consumption",
                        )
                    )
                )
            )

            if cancellation_response.status_code == 200:
                assert attendance_response.status_code == 404
                assert stored_session.status == "cancelled"
                assert stored_attendance.status == "cancelled"
                assert stored_attendance.ledger_id is None
                assert stored_account.balance_units == 60
                assert package_balance.remaining_units == 60
                assert consumption_count == 0
            else:
                assert cancellation_response.status_code == 409
                assert attendance_response.status_code == 200
                assert stored_session.status == "scheduled"
                assert stored_attendance.status == "attended"
                assert stored_attendance.ledger_id is not None
                assert stored_account.balance_units == 30
                assert package_balance.remaining_units == 30
                assert consumption_count == 1
    finally:
        app.dependency_overrides.clear()
