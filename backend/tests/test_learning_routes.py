from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import LessonProgress, MistakeRecord, Problem, ProblemVersion, Submission
from app.main import app
from app.models import User


@pytest.fixture(autouse=True)
def allow_csrf_in_route_tests(monkeypatch):
    monkeypatch.setattr("app.learning_routes._require_origin_and_csrf", lambda request: None)


def setup_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    student = User(
        username="learningstudent",
        display_name="学习学生",
        password_hash="test-hash",
        role="student",
    )
    other_student = User(
        username="otherlearning",
        display_name="其他学生",
        password_hash="test-hash",
        role="student",
    )
    db.add_all([student, other_student])
    db.flush()

    problem = Problem(
        slug="learning-profile-problem",
        title="变量练习",
        status="published",
    )
    db.add(problem)
    db.flush()
    version = ProblemVersion(
        problem_id=problem.id,
        version=1,
        statement_md="练习变量与常量。",
        input_format="输入一个整数。",
        output_format="输出一个整数。",
        constraints_text="整数范围。",
        knowledge_point_ids=["beginner.cpp.constants_variables"],
        status="published",
    )
    db.add(version)
    db.flush()

    base_time = datetime.now(UTC)
    for index, verdict in enumerate(
        ["accepted", "wrong_answer", "compile_error", "queued", "system_error"]
    ):
        db.add(
            Submission(
                user_id=student.id,
                problem_version_id=version.id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status=verdict,
                score=100 if verdict == "accepted" else 0,
                created_at=base_time + timedelta(seconds=index),
            )
        )
    db.add(
        Submission(
            user_id=other_student.id,
            problem_version_id=version.id,
            language="cpp17",
            source_code="int main() { return 0; }",
            status="accepted",
            score=100,
            created_at=base_time,
        )
    )
    db.commit()

    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: student
    return engine, db, student, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_learning_profile_uses_only_own_terminal_student_verdicts():
    from app.lesson_content import list_lessons

    total_lesson_count = len(list_lessons())
    engine, db, student, client = setup_client()
    try:
        db.add_all(
            [
                LessonProgress(
                    user_id=student.id,
                    lesson_id="beginner.cpp.input_output.lesson-01",
                ),
                LessonProgress(
                    user_id=db.query(User).filter_by(username="otherlearning").one().id,
                    lesson_id="beginner.cpp.input_output.lesson-01",
                ),
            ]
        )
        db.commit()
        statements = []

        def capture_statement(_connection, _cursor, statement, _parameters, _context, _many):
            if "FROM submissions" in statement and "JOIN problem_versions" in statement:
                statements.append(statement)

        event.listen(engine, "before_cursor_execute", capture_statement)
        response = client.get("/api/v1/learning/profile")
        event.remove(engine, "before_cursor_execute", capture_statement)
        assert response.status_code == 200
        assert len(statements) == 1
        assert "source_code" not in statements[0]
        payload = response.json()

        assert payload["total_submission_count"] == 5
        assert payload["total_lesson_count"] == total_lesson_count
        assert payload["completed_lesson_count"] == 1
        assert payload["lesson_completion_rate"] == round(1 / total_lesson_count, 4)
        assert payload["analyzed_submission_count"] == 3
        assert payload["pending_submission_count"] == 1
        assert payload["system_error_count"] == 1
        assert payload["analysis_limit_reached"] is False

        assert len(payload["knowledge_points"]) == 1
        point = payload["knowledge_points"][0]
        assert point["id"] == "beginner.cpp.constants_variables"
        assert point["attempts"] == 3
        assert point["accepted_attempts"] == 1
        assert point["failed_attempts"] == 2
        assert point["failure_rate"] == 0.6667
        assert point["error_types"] == {"wrong_answer": 1, "compile_error": 1}
        assert point["review_signal"] == "needs_review"

        assert len(payload["recent_failures"]) == 2
        assert all(
            item["problem_slug"] == "learning-profile-problem"
            for item in payload["recent_failures"]
        )
        assert all("source_code" not in item for item in payload["recent_failures"])
    finally:
        cleanup(engine, db)


def test_learning_profile_is_student_only():
    engine, db, _student, client = setup_client()
    try:
        teacher = User(
            username="learningteacher",
            display_name="教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: teacher
        response = client.get("/api/v1/learning/profile")
        assert response.status_code == 403
    finally:
        cleanup(engine, db)


def test_learning_profile_counts_pending_and_system_errors_beyond_analysis_window():
    engine, db, student, client = setup_client()
    try:
        version = db.query(ProblemVersion).one()
        base_time = datetime.now(UTC) + timedelta(days=1)
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="queued",
                    score=0,
                    created_at=base_time + timedelta(seconds=index),
                )
                for index in range(501)
            ]
            + [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="system_error",
                    score=0,
                    created_at=base_time + timedelta(seconds=600 + index),
                )
                for index in range(2)
            ]
        )
        db.commit()

        response = client.get("/api/v1/learning/profile")
        assert response.status_code == 200
        payload = response.json()

        assert payload["total_submission_count"] == 508
        # The 500-row cap applies to completed student verdicts, not newer
        # queued/system-error rows. Historical completed attempts remain useful.
        assert payload["analysis_limit_reached"] is False
        assert payload["analyzed_submission_count"] == 3
        assert payload["pending_submission_count"] == 502
        assert payload["system_error_count"] == 3
        assert payload["knowledge_points"][0]["attempts"] == 3
    finally:
        cleanup(engine, db)


def test_learning_profile_caps_completed_verdict_analysis_at_500_rows():
    engine, db, student, client = setup_client()
    try:
        version = db.query(ProblemVersion).one()
        base_time = datetime.now(UTC) + timedelta(days=1)
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer",
                    score=0,
                    created_at=base_time + timedelta(seconds=index),
                )
                for index in range(501)
            ]
        )
        db.commit()

        response = client.get("/api/v1/learning/profile")
        assert response.status_code == 200
        payload = response.json()

        # Three earlier terminal attempts plus 501 new failures exceed the
        # analysis cap; only the newest 500 completed verdicts are aggregated.
        assert payload["total_submission_count"] == 506
        assert payload["analyzed_submission_count"] == 500
        assert payload["analysis_limit_reached"] is True
        assert payload["knowledge_points"][0]["attempts"] == 500
    finally:
        cleanup(engine, db)


def test_student_can_save_and_list_own_mistake_records_without_loading_source_code():
    engine, db, student, client = setup_client()
    try:
        failed = db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        statements = []

        def capture_statement(_connection, _cursor, statement, _parameters, _context, _many):
            if "FROM mistake_records" in statement and "JOIN submissions" in statement:
                statements.append(statement)

        event.listen(engine, "before_cursor_execute", capture_statement)
        first = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        second = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        listed = client.get("/api/v1/learning/mistakes")
        filtered = client.get(f"/api/v1/learning/mistakes?submission_id={failed.id}")
        event.remove(engine, "before_cursor_execute", capture_statement)

        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["id"] == second.json()["id"]
        assert first.json()["submission_id"] == str(failed.id)
        assert first.json()["review_status"] == "needs_review"
        assert first.json()["knowledge_points"] == ["常量与变量"]
        assert listed.status_code == 200
        assert len(listed.json()) == 1
        assert len(filtered.json()) == 1
        assert filtered.json()[0]["submission_id"] == str(failed.id)
        assert listed.json()[0]["problem_slug"] == "learning-profile-problem"
        assert statements
        assert all("source_code" not in statement.lower() for statement in statements)
    finally:
        cleanup(engine, db)


def test_mistake_archive_rejects_successful_system_and_foreign_submissions():
    engine, db, student, client = setup_client()
    try:
        accepted = db.query(Submission).filter_by(user_id=student.id, status="accepted").one()
        system_error = (
            db.query(Submission).filter_by(user_id=student.id, status="system_error").one()
        )
        foreign = db.query(Submission).filter(Submission.user_id != student.id).one()

        accepted_response = client.put(f"/api/v1/learning/mistakes/{accepted.id}")
        system_response = client.put(f"/api/v1/learning/mistakes/{system_error.id}")
        foreign_response = client.put(f"/api/v1/learning/mistakes/{foreign.id}")

        assert accepted_response.status_code == 409
        assert system_response.status_code == 409
        assert foreign_response.status_code == 404
    finally:
        cleanup(engine, db)


def test_student_can_update_mistake_review_status_note_and_schedule():
    engine, db, student, client = setup_client()
    try:
        failed = db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        saved = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        mistake_id = UUID(saved.json()["id"])
        next_review_at = (datetime.now(UTC) + timedelta(days=2)).isoformat()

        updated = client.patch(
            f"/api/v1/learning/mistakes/{mistake_id}",
            json={
                "review_status": "mastered",
                "note": "复习了边界条件，并独立完成了改正。",
                "next_review_at": next_review_at,
            },
        )
        assert updated.status_code == 200
        payload = updated.json()
        assert payload["review_status"] == "mastered"
        assert payload["note"] == "复习了边界条件，并独立完成了改正。"
        assert payload["next_review_at"] is not None
        assert payload["last_reviewed_at"] is not None

        empty_update = client.patch(f"/api/v1/learning/mistakes/{mistake_id}", json={})
        assert empty_update.status_code == 422
    finally:
        cleanup(engine, db)


def test_mistake_archive_update_and_delete_are_scoped_to_the_authenticated_student():
    engine, db, student, client = setup_client()
    try:
        failed = db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        saved = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        mistake_id = saved.json()["id"]
        other_student = db.query(User).filter_by(username="otherlearning").one()
        app.dependency_overrides[get_authenticated_user] = lambda: other_student

        forbidden_update = client.patch(
            f"/api/v1/learning/mistakes/{mistake_id}",
            json={"review_status": "dismissed"},
        )
        forbidden_delete = client.delete(f"/api/v1/learning/mistakes/{mistake_id}")
        assert forbidden_update.status_code == 404
        assert forbidden_delete.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: student
        deleted = client.delete(f"/api/v1/learning/mistakes/{mistake_id}")
        assert deleted.status_code == 204
        assert client.get("/api/v1/learning/mistakes").json() == []
    finally:
        cleanup(engine, db)


def test_mistake_archive_list_never_exposes_another_students_records():
    engine, db, student, client = setup_client()
    try:
        own_failure = (
            db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        )
        other_student = db.query(User).filter_by(username="otherlearning").one()
        version = db.query(ProblemVersion).one()
        other_failure = Submission(
            user_id=other_student.id,
            problem_version_id=version.id,
            language="cpp17",
            source_code="int main() { return 1; }",
            status="wrong_answer",
            score=0,
        )
        db.add(other_failure)
        db.commit()

        own_saved = client.put(f"/api/v1/learning/mistakes/{own_failure.id}")
        assert own_saved.status_code == 200
        app.dependency_overrides[get_authenticated_user] = lambda: other_student
        other_saved = client.put(f"/api/v1/learning/mistakes/{other_failure.id}")
        assert other_saved.status_code == 200

        app.dependency_overrides[get_authenticated_user] = lambda: student
        listed = client.get("/api/v1/learning/mistakes")
        assert listed.status_code == 200
        assert [item["submission_id"] for item in listed.json()] == [str(own_failure.id)]
    finally:
        cleanup(engine, db)


def test_mistake_archive_is_student_only():
    engine, db, student, client = setup_client()
    try:
        teacher = User(
            username="mistaketeacher",
            display_name="错题归档教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: teacher

        listed = client.get("/api/v1/learning/mistakes")
        summary = client.get("/api/v1/learning/mistakes/summary")
        saved = db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        save_response = client.put(f"/api/v1/learning/mistakes/{saved.id}")

        assert listed.status_code == 403
        assert summary.status_code == 403
        assert save_response.status_code == 403
    finally:
        cleanup(engine, db)


def test_mistake_review_summary_counts_only_own_records_and_due_items():
    engine, db, student, client = setup_client()
    try:
        other_student = db.query(User).filter_by(username="otherlearning").one()
        now = datetime.now(UTC)
        own_submissions = [
            Submission(
                user_id=student.id,
                problem_version_id=db.query(ProblemVersion).one().id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status="wrong_answer",
                score=0,
            )
            for _ in range(6)
        ]
        other_submission = Submission(
            user_id=other_student.id,
            problem_version_id=db.query(ProblemVersion).one().id,
            language="cpp17",
            source_code="int main() { return 0; }",
            status="wrong_answer",
            score=0,
        )
        db.add_all([*own_submissions, other_submission])
        db.flush()
        db.add_all(
            [
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[0].id,
                    review_status="needs_review",
                    next_review_at=now - timedelta(days=2),
                ),
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[1].id,
                    review_status="reviewing",
                    next_review_at=now - timedelta(hours=1),
                ),
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[2].id,
                    review_status="needs_review",
                    next_review_at=now + timedelta(days=2),
                ),
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[3].id,
                    review_status="needs_review",
                    next_review_at=None,
                ),
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[4].id,
                    review_status="mastered",
                    next_review_at=now - timedelta(days=1),
                ),
                MistakeRecord(
                    user_id=student.id,
                    submission_id=own_submissions[5].id,
                    review_status="dismissed",
                    next_review_at=None,
                ),
                MistakeRecord(
                    user_id=other_student.id,
                    submission_id=other_submission.id,
                    review_status="needs_review",
                    next_review_at=now - timedelta(days=1),
                ),
            ]
        )
        db.commit()

        response = client.get("/api/v1/learning/mistakes/summary")
        assert response.status_code == 200
        assert response.json() == {
            "total_count": 6,
            "needs_review_count": 3,
            "reviewing_count": 1,
            "mastered_count": 1,
            "dismissed_count": 1,
            "due_count": 2,
            "overdue_count": 2,
            "unscheduled_count": 1,
        }
    finally:
        cleanup(engine, db)


def test_mistake_archive_mutations_reject_failed_csrf(monkeypatch):
    engine, db, student, client = setup_client()
    try:
        failed = db.query(Submission).filter_by(user_id=student.id, status="wrong_answer").one()
        saved = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        assert saved.status_code == 200
        mistake_id = saved.json()["id"]

        def reject_request(_request):
            raise HTTPException(status_code=403, detail="Request rejected.")

        monkeypatch.setattr("app.learning_routes._require_origin_and_csrf", reject_request)

        rejected_save = client.put(f"/api/v1/learning/mistakes/{failed.id}")
        rejected_update = client.patch(
            f"/api/v1/learning/mistakes/{mistake_id}",
            json={"note": "不应被写入"},
        )
        rejected_delete = client.delete(f"/api/v1/learning/mistakes/{mistake_id}")

        assert rejected_save.status_code == 403
        assert rejected_update.status_code == 403
        assert rejected_delete.status_code == 403
        record = db.query(MistakeRecord).filter_by(id=UUID(mistake_id)).one()
        assert record.note == ""
        assert record.review_status == "needs_review"
    finally:
        cleanup(engine, db)


def test_mistake_archive_due_only_returns_ordered_due_items_for_current_student():
    engine, db, student, client = setup_client()
    try:
        other_student = db.query(User).filter_by(username="otherlearning").one()
        version_id = db.query(ProblemVersion).one().id
        now = datetime.now(UTC)
        own_submissions = [
            Submission(
                user_id=student.id,
                problem_version_id=version_id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status="wrong_answer",
                score=0,
            )
            for _ in range(5)
        ]
        foreign_submission = Submission(
            user_id=other_student.id,
            problem_version_id=version_id,
            language="cpp17",
            source_code="int main() { return 0; }",
            status="wrong_answer",
            score=0,
        )
        db.add_all([*own_submissions, foreign_submission])
        db.flush()
        due_earlier = MistakeRecord(
            user_id=student.id,
            submission_id=own_submissions[0].id,
            review_status="needs_review",
            next_review_at=now - timedelta(days=3),
        )
        due_later = MistakeRecord(
            user_id=student.id,
            submission_id=own_submissions[1].id,
            review_status="reviewing",
            next_review_at=now - timedelta(hours=1),
        )
        future = MistakeRecord(
            user_id=student.id,
            submission_id=own_submissions[2].id,
            review_status="needs_review",
            next_review_at=now + timedelta(days=1),
        )
        unscheduled = MistakeRecord(
            user_id=student.id,
            submission_id=own_submissions[3].id,
            review_status="needs_review",
            next_review_at=None,
        )
        mastered = MistakeRecord(
            user_id=student.id,
            submission_id=own_submissions[4].id,
            review_status="mastered",
            next_review_at=now - timedelta(days=4),
        )
        foreign_due = MistakeRecord(
            user_id=other_student.id,
            submission_id=foreign_submission.id,
            review_status="needs_review",
            next_review_at=now - timedelta(days=5),
        )
        db.add_all([due_earlier, due_later, future, unscheduled, mastered, foreign_due])
        db.commit()

        response = client.get("/api/v1/learning/mistakes?due_only=true")
        assert response.status_code == 200
        payload = response.json()
        assert [item["id"] for item in payload] == [str(due_earlier.id), str(due_later.id)]
        assert all(item["review_status"] in {"needs_review", "reviewing"} for item in payload)

        combined_filter = client.get(
            "/api/v1/learning/mistakes?due_only=true&review_status=reviewing"
        )
        assert combined_filter.status_code == 200
        assert [item["id"] for item in combined_filter.json()] == [str(due_later.id)]

        paged = client.get("/api/v1/learning/mistakes?due_only=true&limit=1&offset=1")
        assert paged.status_code == 200
        assert [item["id"] for item in paged.json()] == [str(due_later.id)]
    finally:
        cleanup(engine, db)
