import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import LessonProgress, Problem, ProblemVersion
from app.main import app
from app.models import User


@pytest.fixture(autouse=True)
def allow_csrf_in_route_tests(monkeypatch):
    monkeypatch.setattr("app.lesson_routes._require_origin_and_csrf", lambda request: None)


def setup_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    student = User(
        username="lessonprogressstudent",
        display_name="课程学生",
        password_hash="test-hash",
        role="student",
    )
    other_student = User(
        username="lessonprogressother",
        display_name="另一位学生",
        password_hash="test-hash",
        role="student",
    )
    db.add_all([student, other_student])
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: student
    return engine, db, student, other_student, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_lesson_progress_is_idempotent_and_can_be_reset():
    engine, db, _student, _other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        empty = client.get("/api/v1/lessons/me/progress")
        assert empty.status_code == 200
        assert empty.json() == []

        first = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert first.status_code == 200
        first_payload = first.json()
        assert first_payload["lesson_id"] == lesson_id
        assert first_payload["completed_at"]

        repeated = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert repeated.status_code == 200
        assert repeated.json() == first_payload
        assert len(db.scalars(select(LessonProgress)).all()) == 1

        listed = client.get("/api/v1/lessons/me/progress")
        assert listed.status_code == 200
        assert listed.json() == [first_payload]

        reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert reset.status_code == 204
        assert client.get("/api/v1/lessons/me/progress").json() == []

        repeated_reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert repeated_reset.status_code == 204
    finally:
        cleanup(engine, db)


def test_lesson_progress_rejects_unknown_lessons_and_is_user_scoped():
    engine, db, student, other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        unknown = client.put("/api/v1/lessons/not-a-real-lesson/progress")
        assert unknown.status_code == 404

        created = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert created.status_code == 200

        app.dependency_overrides[get_authenticated_user] = lambda: other_student
        other_list = client.get("/api/v1/lessons/me/progress")
        assert other_list.status_code == 200
        assert other_list.json() == []

        other_reset = client.delete(f"/api/v1/lessons/{lesson_id}/progress")
        assert other_reset.status_code == 204

        app.dependency_overrides[get_authenticated_user] = lambda: student
        own_list = client.get("/api/v1/lessons/me/progress")
        assert len(own_list.json()) == 1
        assert own_list.json()[0]["lesson_id"] == lesson_id
    finally:
        cleanup(engine, db)


def test_lesson_progress_mutations_reject_failed_csrf(monkeypatch):
    engine, db, _student, _other_student, client = setup_client()
    lesson_id = "beginner.cpp.input_output.lesson-01"
    try:
        created = client.put(f"/api/v1/lessons/{lesson_id}/progress")
        assert created.status_code == 200
        original_record = db.scalars(select(LessonProgress)).one()

        def reject_request(_request):
            raise HTTPException(status_code=403, detail="Request rejected.")

        monkeypatch.setattr("app.lesson_routes._require_origin_and_csrf", reject_request)

        rejected_put = client.put(
            "/api/v1/lessons/beginner.cpp.constants_variables.lesson-01/progress"
        )
        rejected_delete = client.delete(f"/api/v1/lessons/{lesson_id}/progress")

        assert rejected_put.status_code == 403
        assert rejected_delete.status_code == 403
        assert db.scalars(select(LessonProgress)).one().id == original_record.id
    finally:
        cleanup(engine, db)


def test_lesson_problem_queue_returns_only_published_exact_knowledge_point_matches():
    engine, db, _student, _other_student, client = setup_client()
    try:
        mapped = Problem(slug="lesson-input-output", title="输入输出练习", status="published")
        wrong_point = Problem(slug="lesson-other-topic", title="其他知识点练习", status="published")
        draft = Problem(slug="lesson-draft", title="尚未发布练习", status="draft")
        superseded = Problem(
            slug="lesson-superseded-map", title="知识点已调整的练习", status="published"
        )
        db.add_all([mapped, wrong_point, draft, superseded])
        db.flush()
        db.add_all(
            [
                ProblemVersion(
                    problem_id=mapped.id,
                    version=1,
                    statement_md="输入输出练习题。",
                    input_format="输入一个整数。",
                    output_format="输出该整数。",
                    constraints_text="整数范围。",
                    samples=[{"input": "5", "output": "5"}],
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    tags=["基础"],
                    difficulty="入门",
                    status="published",
                ),
                ProblemVersion(
                    problem_id=mapped.id,
                    version=2,
                    statement_md="输入输出练习题第二版。",
                    input_format="输入两个整数。",
                    output_format="输出结果。",
                    constraints_text="整数范围。",
                    samples=[{"input": "2 3", "output": "5"}],
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    tags=["进阶"],
                    difficulty="提高",
                    status="published",
                ),
                ProblemVersion(
                    problem_id=wrong_point.id,
                    version=1,
                    statement_md="其他知识点练习。",
                    input_format="输入。",
                    output_format="输出。",
                    constraints_text="范围。",
                    samples=[{"input": "1", "output": "1"}],
                    knowledge_point_ids=["beginner.cpp.constants_variables"],
                    status="published",
                ),
                ProblemVersion(
                    problem_id=superseded.id,
                    version=1,
                    statement_md="旧知识点映射。",
                    input_format="输入。",
                    output_format="输出。",
                    constraints_text="范围。",
                    samples=[{"input": "1", "output": "1"}],
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    status="published",
                ),
                ProblemVersion(
                    problem_id=superseded.id,
                    version=2,
                    statement_md="新知识点映射。",
                    input_format="输入。",
                    output_format="输出。",
                    constraints_text="范围。",
                    samples=[{"input": "1", "output": "1"}],
                    knowledge_point_ids=["beginner.cpp.constants_variables"],
                    status="published",
                ),
                ProblemVersion(
                    problem_id=draft.id,
                    version=1,
                    statement_md="草稿题。",
                    input_format="输入。",
                    output_format="输出。",
                    constraints_text="范围。",
                    samples=[{"input": "1", "output": "1"}],
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    status="draft",
                ),
            ]
        )
        db.commit()

        response = client.get("/api/v1/lessons/beginner.cpp.input_output.lesson-01/problems")
        assert response.status_code == 200
        payload = response.json()
        assert len(payload) == 1
        assert payload[0]["slug"] == "lesson-input-output"
        assert payload[0]["title"] == "输入输出练习"
        assert payload[0]["difficulty"] == "提高"
        assert payload[0]["tags"] == ["进阶"]
        assert all(item["slug"] != "lesson-superseded-map" for item in payload)

        unknown = client.get("/api/v1/lessons/not-a-real-lesson/problems")
        assert unknown.status_code == 404
    finally:
        cleanup(engine, db)

def test_lesson_problem_queue_keeps_last_published_mapping_when_newer_revision_is_draft():
    engine, db, _student, _other_student, client = setup_client()
    try:
        problem = Problem(
            slug="lesson-published-before-draft",
            title="已发布版本仍可用于课程练习",
            status="published",
        )
        db.add(problem)
        db.flush()
        db.add_all(
            [
                ProblemVersion(
                    problem_id=problem.id,
                    version=1,
                    statement_md="已审核发布的输入输出题。",
                    input_format="输入一个整数。",
                    output_format="输出该整数。",
                    constraints_text="整数范围。",
                    samples=[{"input": "8", "output": "8"}],
                    knowledge_point_ids=["beginner.cpp.input_output"],
                    tags=["已审核"],
                    difficulty="入门",
                    status="published",
                ),
                ProblemVersion(
                    problem_id=problem.id,
                    version=2,
                    statement_md="尚未审核的新修订。",
                    input_format="新的输入。",
                    output_format="新的输出。",
                    constraints_text="新的范围。",
                    samples=[{"input": "9", "output": "9"}],
                    knowledge_point_ids=["beginner.cpp.constants_variables"],
                    tags=["待审核"],
                    difficulty="提高",
                    status="draft",
                ),
            ]
        )
        db.commit()

        response = client.get("/api/v1/lessons/beginner.cpp.input_output.lesson-01/problems")

        assert response.status_code == 200
        assert response.json() == [
            {
                "id": str(problem.id),
                "slug": "lesson-published-before-draft",
                "title": "已发布版本仍可用于课程练习",
                "difficulty": "入门",
                "tags": ["已审核"],
            }
        ]
    finally:
        cleanup(engine, db)

def test_lesson_problem_queue_returns_empty_when_lesson_has_no_knowledge_point(monkeypatch):
    engine, db, _student, _other_student, client = setup_client()
    try:
        problem = Problem(
            slug="lesson-unmapped-topic",
            title="不应被错误关联的题目",
            status="published",
        )
        db.add(problem)
        db.flush()
        db.add(
            ProblemVersion(
                problem_id=problem.id,
                version=1,
                statement_md="已发布题目。",
                input_format="输入。",
                output_format="输出。",
                constraints_text="范围。",
                samples=[{"input": "1", "output": "1"}],
                knowledge_point_ids=["beginner.cpp.input_output"],
                status="published",
            )
        )
        db.commit()

        monkeypatch.setattr(
            "app.lesson_routes.get_lesson",
            lambda lesson_id: {"id": lesson_id, "title": "尚未完成知识点映射"},
        )

        response = client.get(
            "/api/v1/lessons/beginner.cpp.input_output.lesson-01/problems"
        )

        assert response.status_code == 200
        assert response.json() == []
    finally:
        cleanup(engine, db)
