"""PostgreSQL integration coverage for concurrent teacher scheduling."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select

from app.authorization import get_authenticated_user
from app.db import SessionLocal, engine, get_db
from app.domain_models import Classroom, LessonSession
from app.main import app
from app.models import User


@pytest.mark.skipif(
    engine.dialect.name != "postgresql",
    reason="Teacher-row locking must be verified against PostgreSQL, not SQLite.",
)
def test_concurrent_overlapping_sessions_for_one_teacher_are_serialized(monkeypatch):
    """Overlapping bookings across different classrooms cannot both be accepted."""
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    suffix = uuid4().hex[:12]
    db = SessionLocal()
    try:
        teacher = User(
            username=f"pgschedule{suffix}",
            display_name="PostgreSQL schedule teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher)
        db.flush()
        classrooms = [
            Classroom(teacher_id=teacher.id, name=f"Schedule classroom {index}")
            for index in range(2)
        ]
        db.add_all(classrooms)
        db.flush()
        teacher_actor = teacher
        classroom_ids = [item.id for item in classrooms]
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
    starts = datetime.now(UTC) + timedelta(days=3)
    payloads = [
        {
            "title": f"Concurrent scheduled lesson {index}",
            "starts_at": starts.isoformat(),
            "ends_at": (starts + timedelta(hours=1)).isoformat(),
            "unit_cost_minutes": 60,
        }
        for index in range(2)
    ]
    try:
        def create_session(index: int):
            return clients[index].post(
                f"/api/v1/teacher/classrooms/{classroom_ids[index]}/lesson-sessions",
                json=payloads[index],
            )

        teacher_lock_barrier = Barrier(2)

        def synchronize_teacher_lock(conn, cursor, statement, parameters, context, executemany):
            if "FROM users" in statement and "FOR UPDATE" in statement:
                teacher_lock_barrier.wait(timeout=15)

        event.listen(engine, "before_cursor_execute", synchronize_teacher_lock)
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                responses = list(executor.map(create_session, (0, 1)))
        finally:
            event.remove(engine, "before_cursor_execute", synchronize_teacher_lock)

        assert sorted(response.status_code for response in responses) == [201, 409]
        with SessionLocal() as verify:
            accepted = list(
                verify.scalars(
                    select(LessonSession).where(
                        LessonSession.classroom_id.in_(classroom_ids)
                    )
                )
            )
            assert len(accepted) == 1
            assert accepted[0].starts_at == starts
            assert accepted[0].ends_at == starts + timedelta(hours=1)
    finally:
        app.dependency_overrides.clear()
