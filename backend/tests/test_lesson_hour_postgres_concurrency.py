"""PostgreSQL integration coverage for concurrent lesson-hour consumption."""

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
    LessonHourLedgerAllocation,
    LessonHourPackage,
    LessonHourPackageBalance,
    LessonSession,
)
from app.main import app
from app.models import User


@pytest.mark.skipif(
    engine.dialect.name != "postgresql",
    reason="Row-level locking must be verified against PostgreSQL, not SQLite.",
)
def test_concurrent_attendance_for_one_student_cannot_overdraw_account(monkeypatch):
    """Different attendance rows still serialize on the shared account row."""
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    suffix = uuid4().hex[:12]
    db = SessionLocal()
    try:
        teacher = User(
            username=f"pgteach{suffix}",
            display_name="PostgreSQL concurrency teacher",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username=f"pgstud{suffix}",
            display_name="PostgreSQL concurrency student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher, student])
        db.flush()

        classroom = Classroom(teacher_id=teacher.id, name="Concurrency integration")
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add_all([classroom, account])
        db.flush()
        db.add(
            ClassroomMembership(classroom_id=classroom.id, student_id=student.id)
        )
        package = LessonHourPackage(
            account_id=account.id,
            title="Concurrency test package",
            total_units=60,
            source_type="gift",
            note="PostgreSQL integration fixture",
            created_by=teacher.id,
        )
        db.add(package)
        db.flush()
        db.add(
            LessonHourPackageBalance(package_id=package.id, remaining_units=60)
        )

        attendance_ids = []
        now = datetime.now(UTC)
        for offset in range(2):
            lesson = LessonSession(
                classroom_id=classroom.id,
                title=f"Concurrent lesson {offset}",
                starts_at=now + timedelta(days=offset + 1),
                ends_at=now + timedelta(days=offset + 1, hours=1),
                unit_cost_minutes=40,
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
            attendance_ids.append((lesson.id, attendance.id))

        replay_lesson = LessonSession(
            classroom_id=classroom.id,
            title="Concurrent duplicate confirmation",
            starts_at=now + timedelta(days=4),
            ends_at=now + timedelta(days=4, hours=1),
            unit_cost_minutes=20,
            created_by=teacher.id,
        )
        db.add(replay_lesson)
        db.flush()
        replay_attendance = LessonAttendance(
            session_id=replay_lesson.id,
            student_id=student.id,
            status="pending",
        )
        db.add(replay_attendance)
        db.flush()
        replay_session_id = replay_lesson.id
        teacher_actor = teacher
        student_id = student.id
        db.commit()
    finally:
        db.close()

    def get_test_db():
        session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    # Both requests use independent SQLAlchemy sessions/connections. The account
    # row lock in the attendance route must serialize their balance checks.
    app.dependency_overrides[get_db] = get_test_db
    app.dependency_overrides[get_authenticated_user] = lambda: teacher_actor
    clients = [TestClient(app), TestClient(app)]
    try:
        def attend(index: int):
            session_id, _attendance_id = attendance_ids[index]
            return clients[index].post(
                f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student_id}",
                json={"status": "attended"},
            )

        account_lock_barrier = Barrier(2)

        def synchronize_account_lock(conn, cursor, statement, parameters, context, executemany):
            if "lesson_hour_accounts" in statement and "FOR UPDATE" in statement:
                account_lock_barrier.wait(timeout=15)

        event.listen(engine, "before_cursor_execute", synchronize_account_lock)
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                responses = list(executor.map(attend, (0, 1)))
        finally:
            event.remove(engine, "before_cursor_execute", synchronize_account_lock)

        assert sorted(response.status_code for response in responses) == [200, 409]

        # Concurrent retries for the same attendance must be idempotent: one
        # request consumes the remaining 20 minutes, the other replays it.
        def repeat_attendance(index: int):
            return clients[index].post(
                f"/api/v1/teacher/lesson-sessions/{replay_session_id}/attendance/{student_id}",
                json={"status": "attended"},
            )

        with ThreadPoolExecutor(max_workers=2) as executor:
            replay_responses = list(executor.map(repeat_attendance, (0, 1)))

        assert [response.status_code for response in replay_responses] == [200, 200]
        assert sorted(response.json()["replayed"] for response in replay_responses) == [
            False,
            True,
        ]
        with SessionLocal() as verify:
            stored_account = verify.scalar(
                select(LessonHourAccount).where(
                    LessonHourAccount.student_id == student_id
                )
            )
            package_balance = verify.scalar(
                select(LessonHourPackageBalance).where(
                    LessonHourPackageBalance.package_id == package.id
                )
            )
            consumptions = list(
                verify.scalars(
                    select(LessonHourLedger).where(
                        LessonHourLedger.account_id == stored_account.id,
                        LessonHourLedger.entry_type == "consumption",
                    )
                )
            )
            allocations = list(
                verify.scalars(
                    select(LessonHourLedgerAllocation).where(
                        LessonHourLedgerAllocation.ledger_id.in_(
                            [entry.id for entry in consumptions]
                        )
                    )
                )
            )
            statuses = list(
                verify.scalars(
                    select(LessonAttendance.status).where(
                        LessonAttendance.id.in_(
                            [item[1] for item in attendance_ids]
                        )
                    )
                )
            )

            assert stored_account.balance_units == 0
            assert package_balance.remaining_units == 0
            assert len(consumptions) == 2
            assert sum(item.delta_units for item in allocations) == -60
            assert sorted(statuses) == ["attended", "pending"]
            assert verify.get(LessonAttendance, replay_attendance.id).status == "attended"
    finally:
        app.dependency_overrides.clear()
