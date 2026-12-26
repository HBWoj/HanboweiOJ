from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.db import engine
from app.domain_models import Classroom, ClassroomMembership, LessonSession
from app.lesson_hour_routes import LessonSessionCreate, create_lesson_session
from app.models import User

pytestmark = pytest.mark.skipif(
    engine.dialect.name != "postgresql",
    reason="PostgreSQL row-lock semantics are required",
)


def test_postgres_concurrent_scheduling_serializes_shared_student(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    token = uuid4().hex[:8]
    with Session(engine) as db:
        admin = User(
            username=f"schedule_admin_{token}",
            display_name="Schedule Admin",
            password_hash="test-hash",
            role="admin",
        )
        teacher_one = User(
            username=f"schedule_teacher_one_{token}",
            display_name="Teacher One",
            password_hash="test-hash",
            role="teacher",
        )
        teacher_two = User(
            username=f"schedule_teacher_two_{token}",
            display_name="Teacher Two",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username=f"schedule_student_{token}",
            display_name="Shared Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([admin, teacher_one, teacher_two, student])
        db.flush()
        classroom_one = Classroom(teacher_id=teacher_one.id, name=f"Class One {token}")
        classroom_two = Classroom(teacher_id=teacher_two.id, name=f"Class Two {token}")
        db.add_all([classroom_one, classroom_two])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(
                    classroom_id=classroom_one.id,
                    student_id=student.id,
                    status="active",
                ),
                ClassroomMembership(
                    classroom_id=classroom_two.id,
                    student_id=student.id,
                    status="active",
                ),
            ]
        )
        db.commit()
        admin_id = admin.id
        classroom_ids = [classroom_one.id, classroom_two.id]

    starts = datetime(2027, 4, 1, 9, 0, tzinfo=UTC)
    barrier = Barrier(2)

    def schedule(classroom_id, title):
        with Session(engine) as db:
            actor = db.get(User, admin_id)
            barrier.wait(timeout=10)
            payload = LessonSessionCreate(
                title=title,
                starts_at=starts,
                ends_at=starts + timedelta(hours=1),
                unit_cost_minutes=30,
            )
            request = Request(
                {
                    "type": "http",
                    "method": "POST",
                    "path": "/api/v1/teacher/classrooms/sessions",
                    "headers": [],
                    "query_string": b"",
                }
            )
            try:
                create_lesson_session(classroom_id, payload, request, db, actor)
                return 201
            except HTTPException as exc:
                db.rollback()
                return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(schedule, classroom_ids[0], "Concurrent One"),
            executor.submit(schedule, classroom_ids[1], "Concurrent Two"),
        ]
        statuses = sorted(future.result(timeout=30) for future in futures)

    assert statuses == [201, 409]
    with Session(engine) as db:
        created = list(
            db.scalars(
                select(LessonSession).where(
                    LessonSession.classroom_id.in_(classroom_ids)
                )
            )
        )
        assert len(created) == 1
