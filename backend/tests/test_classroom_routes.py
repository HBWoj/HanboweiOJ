from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
from app.domain_models import (
    Assignment,
    Classroom,
    ClassroomMembership,
    LessonAttendance,
    LessonProgress,
    Problem,
    ProblemVersion,
    Submission,
)
from app.main import app
from app.models import User


def setup_client(role: str, username: str):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = Session(engine)
    actor = User(
        username=username,
        display_name=username,
        password_hash="test-hash",
        role=role,
    )
    db.add(actor)
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_authenticated_user] = lambda: actor
    return engine, db, actor, TestClient(app)


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_teacher_can_create_class_and_add_student(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "classteacher")
    try:
        student = User(
            username="classstudent",
            display_name="Class Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()

        created = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "C++ 入门班"},
        )
        assert created.status_code == 201
        classroom_id = created.json()["id"]

        added = client.post(
            f"/api/v1/teacher/classrooms/{classroom_id}/students",
            json={"student_id": str(student.id)},
        )
        assert added.status_code == 200
        assert added.json()["status"] == "active"

        membership = db.query(ClassroomMembership).one()
        assert (
            membership.classroom_id == classroom_id or str(membership.classroom_id) == classroom_id
        )
        assert membership.student_id == student.id
        assert teacher.id == db.get(Classroom, UUID(classroom_id)).teacher_id
    finally:
        cleanup(engine, db)


def test_student_cannot_create_class_or_manage_members(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _student, client = setup_client("student", "ordinarystudent")
    try:
        response = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "Unauthorized"},
        )
        assert response.status_code == 403

        versions = client.get("/api/v1/assignable-problem-versions")
        assert versions.status_code == 200
        assert versions.json() == []
    finally:
        cleanup(engine, db)


def test_teacher_cannot_add_non_student_to_class(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "teacherrolecheck")
    try:
        other_teacher = User(
            username="otherteacher",
            display_name="Other Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        created = client.post(
            "/api/v1/teacher/classrooms",
            json={"name": "Role Check"},
        )
        response = client.post(
            f"/api/v1/teacher/classrooms/{created.json()['id']}/students",
            json={"student_id": str(other_teacher.id)},
        )
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_teacher_cannot_manage_another_teachers_class(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "owningteacher")
    try:
        other_teacher = User(
            username="classowner",
            display_name="Class Owner",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.flush()
        classroom = Classroom(teacher_id=other_teacher.id, name="Other Teacher Class")
        db.add(classroom)
        db.commit()

        response = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/students",
            json={"student_id": str(teacher.id)},
        )
        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_assignment_requires_published_problem_and_student_membership(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "assignmentteacher")
    try:
        student = User(
            username="assignmentstudent",
            display_name="Assignment Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        classroom = Classroom(teacher_id=teacher.id, name="Assignment Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        problem = Problem(
            slug="assignment-problem", title="作业题", owner_id=teacher.id, status="published"
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add(version)
        db.commit()

        now = datetime.now(UTC)
        response = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "第一份作业",
                "instructions": "独立完成",
                "available_at": now.isoformat(),
                "due_at": (now + timedelta(days=3)).isoformat(),
            },
        )
        assert response.status_code == 201
        assert response.json()["status"] == "published"
        assert response.json()["instructions"] == "独立完成"
        assert db.query(Assignment).count() == 1

        future = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "即将开放的作业",
                "available_at": (now + timedelta(days=1)).isoformat(),
                "due_at": (now + timedelta(days=2)).isoformat(),
            },
        )
        assert future.status_code == 201
        assert db.query(Assignment).count() == 2

        app.dependency_overrides[get_authenticated_user] = lambda: student
        listing = client.get("/api/v1/assignments")
        assert listing.status_code == 200
        # Future assignments remain hidden from students until their opening time.
        assert len(listing.json()) == 1
        listed_titles = {item["title"] for item in listing.json()}
        assert listed_titles == {"第一份作业"}

        # Teachers can still review their scheduled assignments before opening.
        app.dependency_overrides[get_authenticated_user] = lambda: teacher
        teacher_listing = client.get("/api/v1/assignments")
        assert teacher_listing.status_code == 200
        assert len(teacher_listing.json()) == 2
    finally:
        cleanup(engine, db)


def test_assignment_rejects_naive_or_reversed_dates(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "dateteacher")
    try:
        classroom = Classroom(teacher_id=teacher.id, name="Date Class")
        problem = Problem(slug="date-problem", title="日期题", status="published")
        db.add_all([classroom, problem])
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add(version)
        db.commit()

        naive = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "无时区",
                "available_at": "2026-12-03T10:00:00",
            },
        )
        assert naive.status_code == 422

        now = datetime.now(UTC)
        reversed_window = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments",
            json={
                "problem_version_id": str(version.id),
                "title": "时间倒置",
                "available_at": (now + timedelta(days=2)).isoformat(),
                "due_at": now.isoformat(),
            },
        )
        assert reversed_window.status_code == 422
    finally:
        cleanup(engine, db)


def test_assignable_problem_versions_only_exposes_published_versions():
    engine, db, teacher, client = setup_client("teacher", "assignableteacher")
    try:
        published = Problem(
            slug="ready-problem",
            title="已发布题目",
            owner_id=teacher.id,
            status="published",
        )
        draft_problem = Problem(
            slug="draft-problem",
            title="草稿题目",
            owner_id=teacher.id,
            status="draft",
        )
        db.add_all([published, draft_problem])
        db.flush()
        published_version = ProblemVersion(
            problem_id=published.id,
            version=1,
            statement_md="题目",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        draft_revision = ProblemVersion(
            problem_id=published.id,
            version=2,
            statement_md="新草稿",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="draft",
        )
        hidden_version = ProblemVersion(
            problem_id=draft_problem.id,
            version=1,
            statement_md="未发布",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
            status="published",
        )
        db.add_all([published_version, draft_revision, hidden_version])
        db.commit()

        response = client.get("/api/v1/assignable-problem-versions")
        assert response.status_code == 200
        assert response.json() == [
            {
                "id": str(published_version.id),
                "slug": "ready-problem",
                "title": "已发布题目",
                "version": 1,
            }
        ]
    finally:
        cleanup(engine, db)


def test_teacher_assignment_progress_is_scoped_and_excludes_system_errors_from_best_score():
    engine, db, teacher, client = setup_client("teacher", "progressowner")
    try:
        student = User(
            username="progressstudent",
            display_name="Progress Student",
            password_hash="test-hash",
            role="student",
        )
        no_attempt_student = User(
            username="noattempt",
            display_name="No Attempt",
            password_hash="test-hash",
            role="student",
        )
        pending_student = User(
            username="pendingstudent",
            display_name="Pending Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([student, no_attempt_student, pending_student])
        classroom = Classroom(teacher_id=teacher.id, name="Progress Class")
        db.add(classroom)
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=classroom.id, student_id=student.id),
                ClassroomMembership(classroom_id=classroom.id, student_id=no_attempt_student.id),
                ClassroomMembership(classroom_id=classroom.id, student_id=pending_student.id),
            ]
        )
        problem = Problem(
            slug="progress-problem",
            title="Progress Problem",
            owner_id=teacher.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="Statement",
            input_format="Input",
            output_format="Output",
            constraints_text="Constraints",
            status="published",
        )
        db.add(version)
        db.flush()
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="Progress Assignment",
            status="published",
        )
        db.add(assignment)
        db.flush()

        now = datetime.now(UTC)
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer",
                    score=60,
                    created_at=now - timedelta(minutes=2),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 1; }",
                    status="system_error",
                    score=0,
                    created_at=now - timedelta(minutes=1),
                ),
                Submission(
                    user_id=pending_student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="queued",
                    score=0,
                    created_at=now,
                ),
            ]
        )
        db.commit()

        response = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments/{assignment.id}/progress"
        )
        assert response.status_code == 200
        progress = {item["student_id"]: item for item in response.json()}
        student_progress = progress[str(student.id)]
        assert student_progress["submission_count"] == 2
        assert student_progress["latest_status"] == "system_error"
        assert student_progress["latest_score"] == 0
        assert student_progress["best_score"] == 60
        assert student_progress["accepted"] is False
        assert student_progress["system_error_count"] == 1
        assert "source_code" not in student_progress

        untouched = progress[str(no_attempt_student.id)]
        assert untouched["submission_count"] == 0
        assert untouched["latest_status"] is None
        assert untouched["best_score"] is None

        waiting = progress[str(pending_student.id)]
        assert waiting["submission_count"] == 1
        assert waiting["latest_status"] == "queued"
        assert waiting["pending"] is True
        assert waiting["best_score"] is None

        other_teacher = User(
            username="progressother",
            display_name="Other Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        forbidden = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/assignments/{assignment.id}/progress"
        )
        assert forbidden.status_code == 404
    finally:
        cleanup(engine, db)


def test_classroom_list_batches_active_member_counts():
    engine, db, teacher, client = setup_client("teacher", "classcountteacher")
    try:
        first = Classroom(teacher_id=teacher.id, name="第一班")
        second = Classroom(teacher_id=teacher.id, name="第二班")
        student_one = User(
            username="classcountone",
            display_name="学生一",
            password_hash="test-hash",
            role="student",
        )
        student_two = User(
            username="classcounttwo",
            display_name="学生二",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([first, second, student_one, student_two])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(
                    classroom_id=first.id,
                    student_id=student_one.id,
                    status="active",
                ),
                ClassroomMembership(
                    classroom_id=first.id,
                    student_id=student_two.id,
                    status="left",
                ),
                ClassroomMembership(
                    classroom_id=second.id,
                    student_id=student_two.id,
                    status="active",
                ),
            ]
        )
        db.commit()

        membership_count_queries = []

        def record_membership_count(_conn, _cursor, statement, _parameters, _context, _many):
            normalized = statement.lower()
            if "from classroom_memberships" in normalized and "count(" in normalized:
                membership_count_queries.append(statement)

        event.listen(engine, "before_cursor_execute", record_membership_count)
        response = client.get("/api/v1/classrooms")
        event.remove(engine, "before_cursor_execute", record_membership_count)

        assert response.status_code == 200
        counts = {item["name"]: item["student_count"] for item in response.json()}
        assert counts == {"第一班": 1, "第二班": 1}
        assert len(membership_count_queries) == 1
    finally:
        cleanup(engine, db)


def test_teacher_classroom_learning_summary_is_evidence_based_and_hides_source_code():
    engine, db, teacher, client = setup_client("teacher", "classlearningteacher")
    try:
        student = User(
            username="classlearningstudent",
            display_name="学习学生",
            password_hash="test-hash",
            role="student",
        )
        inactive_student = User(
            username="classlearninginactive",
            display_name="已退出学生",
            password_hash="test-hash",
            role="student",
        )
        disabled_student = User(
            username="classlearningdisabled",
            display_name="停用学生",
            password_hash="test-hash",
            role="student",
            is_active=False,
        )
        untouched = User(
            username="classlearninguntouched",
            display_name="未提交学生",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([student, untouched, inactive_student, disabled_student])
        classroom = Classroom(teacher_id=teacher.id, name="学习分析班")
        db.add(classroom)
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=classroom.id, student_id=student.id),
                ClassroomMembership(classroom_id=classroom.id, student_id=untouched.id),
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=inactive_student.id,
                    status="left",
                ),
                ClassroomMembership(classroom_id=classroom.id, student_id=disabled_student.id),
            ]
        )
        problem = Problem(
            slug="class-learning-problem",
            title="班级学习分析题",
            owner_id=teacher.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目内容",
            input_format="输入",
            output_format="输出",
            constraints_text="数据范围",
            status="published",
            knowledge_point_ids=["beginner.cpp.constants_variables"],
        )
        db.add(version)
        db.flush()
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="班级练习",
            status="published",
        )
        db.add(assignment)
        db.flush()

        now = datetime.now(UTC)
        statuses = ["wrong_answer", "wrong_answer", "accepted", "system_error", "queued"]
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status=verdict,
                    score=100 if verdict == "accepted" else 0,
                    created_at=now + timedelta(seconds=index),
                )
                for index, verdict in enumerate(statuses)
            ]
        )
        db.commit()

        statements = []

        def capture_statement(_connection, _cursor, statement, _parameters, _context, _many):
            if "from submissions" in statement.lower():
                statements.append(statement)

        event.listen(engine, "before_cursor_execute", capture_statement)
        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning")
        event.remove(engine, "before_cursor_execute", capture_statement)

        assert response.status_code == 200
        summaries = {item["student_id"]: item for item in response.json()}
        progress = summaries[str(student.id)]
        assert progress["total_submission_count"] == 5
        assert progress["analyzed_submission_count"] == 3
        assert progress["pending_submission_count"] == 1
        assert progress["system_error_count"] == 1
        assert progress["analysis_limit_reached"] is False
        assert len(progress["knowledge_points"]) == 1
        point = progress["knowledge_points"][0]
        assert point["attempts"] == 3
        assert point["accepted_attempts"] == 1
        assert point["failed_attempts"] == 2
        assert point["review_signal"] == "needs_review"
        assert point["error_types"] == {"wrong_answer": 2}
        evidence_ids = point["evidence_submission_ids"]
        assert len(evidence_ids) == 3
        assert len(set(evidence_ids)) == 3
        assert set(evidence_ids) == {
            str(item)
            for item in db.scalars(
                select(Submission.id).where(
                    Submission.user_id == student.id,
                    Submission.status.in_(("wrong_answer", "accepted")),
                )
            )
        }
        assert len(progress["recent_failures"]) == 2
        assert "source_code" not in progress
        assert statements
        assert all("source_code" not in statement.lower() for statement in statements)

        untouched_progress = summaries[str(untouched.id)]
        assert untouched_progress["total_submission_count"] == 0
        assert untouched_progress["knowledge_points"] == []
        assert untouched_progress["recent_failures"] == []
        assert str(inactive_student.id) not in summaries
        assert str(disabled_student.id) not in summaries

        other_teacher = User(
            username="classlearningother",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        forbidden_teacher = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning")
        assert forbidden_teacher.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: student
        forbidden_student = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning")
        assert forbidden_student.status_code == 403
    finally:
        cleanup(engine, db)


def test_teacher_classroom_learning_summary_uses_latest_500_terminal_submissions():
    from app.lesson_content import list_lessons

    total_lesson_count = len(list_lessons())
    engine, db, teacher, client = setup_client("teacher", "classlearningwindowteacher")
    try:
        student = User(
            username="classlearningwindowstudent",
            display_name="窗口学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        classroom = Classroom(teacher_id=teacher.id, name="分析窗口班")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        problem = Problem(
            slug="class-learning-window-problem",
            title="分析窗口题",
            owner_id=teacher.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目内容",
            input_format="输入",
            output_format="输出",
            constraints_text="数据范围",
            status="published",
            knowledge_point_ids=["beginner.cpp.constants_variables"],
        )
        db.add(version)
        db.flush()
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="窗口练习",
            status="published",
        )
        db.add(assignment)
        db.flush()

        now = datetime.now(UTC)
        db.add(LessonProgress(user_id=student.id, lesson_id="beginner.cpp.input_output.lesson-01"))
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer" if index == 0 else "accepted",
                    score=0 if index == 0 else 100,
                    created_at=now + timedelta(microseconds=index),
                )
                for index in range(501)
            ]
        )
        db.commit()

        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning")

        assert response.status_code == 200
        progress = response.json()[0]
        assert progress["student_id"] == str(student.id)
        assert progress["total_submission_count"] == 501
        assert progress["total_lesson_count"] == total_lesson_count
        assert progress["completed_lesson_count"] == 1
        assert progress["lesson_completion_rate"] == round(1 / total_lesson_count, 4)
        assert progress["analyzed_submission_count"] == 500
        assert progress["analysis_limit_reached"] is True
        assert len(progress["knowledge_points"]) == 1
        point = progress["knowledge_points"][0]
        assert point["id"] == "beginner.cpp.constants_variables"
        assert point["attempts"] == 500
        assert point["accepted_attempts"] == 500
        assert point["failed_attempts"] == 0
        assert point["failure_rate"] == 0.0
        assert point["review_signal"] == "steady"
        assert point["error_types"] == {}
        assert len(point["evidence_submission_ids"]) == 5
        assert len(set(point["evidence_submission_ids"])) == 5
        expected_evidence_ids = [
            str(item)
            for item in db.scalars(
                select(Submission.id)
                .where(Submission.user_id == student.id)
                .order_by(Submission.created_at.desc(), Submission.id.desc())
                .limit(5)
            )
        ]
        assert point["evidence_submission_ids"] == expected_evidence_ids
        assert progress["recent_failures"] == []
    finally:
        cleanup(engine, db)


def test_teacher_classroom_learning_trend_is_bounded_and_scoped():
    engine, db, teacher, client = setup_client("teacher", "classtrendteacher")
    try:
        student = User(
            username="classtrendstudent",
            display_name="趋势学生",
            password_hash="test-hash",
            role="student",
        )
        inactive_student = User(
            username="classtrendinactive",
            display_name="停用学生",
            password_hash="test-hash",
            role="student",
            is_active=False,
        )
        db.add_all([student, inactive_student])
        classroom = Classroom(teacher_id=teacher.id, name="趋势分析班")
        db.add(classroom)
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=classroom.id, student_id=student.id),
                ClassroomMembership(classroom_id=classroom.id, student_id=inactive_student.id),
            ]
        )
        problem = Problem(
            slug="class-learning-trend-problem",
            title="趋势分析题",
            owner_id=teacher.id,
            status="published",
        )
        db.add(problem)
        db.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题目内容",
            input_format="输入",
            output_format="输出",
            constraints_text="数据范围",
            status="published",
            knowledge_point_ids=["beginner.cpp.constants_variables"],
        )
        db.add(version)
        db.flush()
        assignment = Assignment(
            classroom_id=classroom.id,
            created_by=teacher.id,
            problem_version_id=version.id,
            title="趋势作业",
            status="published",
        )
        db.add(assignment)
        db.flush()

        now = datetime.now(UTC)
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="accepted",
                    score=100,
                    created_at=now - timedelta(minutes=4),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer",
                    score=0,
                    created_at=now - timedelta(minutes=3),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="queued",
                    score=0,
                    created_at=now - timedelta(minutes=2),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="system_error",
                    score=0,
                    created_at=now - timedelta(minutes=1),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="accepted",
                    score=100,
                    created_at=now - timedelta(days=8),
                ),
                Submission(
                    user_id=inactive_student.id,
                    problem_version_id=version.id,
                    assignment_id=assignment.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="accepted",
                    score=100,
                    created_at=now - timedelta(minutes=1),
                ),
            ]
        )
        db.commit()

        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/trend?days=7")

        assert response.status_code == 200
        trend = response.json()
        assert len(trend) == 7
        today = trend[-1]
        assert today["total_submissions"] == 4
        assert today["completed_submissions"] == 2
        assert today["accepted_submissions"] == 1
        assert today["failed_submissions"] == 1
        assert today["pending_submissions"] == 1
        assert today["system_errors"] == 1
        assert today["active_students"] == 1
        assert all(item["total_submissions"] == 0 for item in trend[:-1])

        invalid_window = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/learning/trend?days=6"
        )
        assert invalid_window.status_code == 422

        other_teacher = User(
            username="classtrendother",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        forbidden_teacher = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/trend")
        assert forbidden_teacher.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: student
        forbidden_student = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/trend")
        assert forbidden_student.status_code == 403
    finally:
        cleanup(engine, db)


def test_teacher_classroom_curriculum_progress_aggregates_only_active_students():
    from app.lesson_content import list_lessons

    engine, db, teacher, client = setup_client("teacher", "classcurriculumteacher")
    try:
        student_one = User(
            username="classcurriculumone",
            display_name="课程学生一",
            password_hash="test-hash",
            role="student",
        )
        student_two = User(
            username="classcurriculumtwo",
            display_name="课程学生二",
            password_hash="test-hash",
            role="student",
        )
        inactive_student = User(
            username="classcurriculuminactive",
            display_name="已退出课程学生",
            password_hash="test-hash",
            role="student",
        )
        disabled_student = User(
            username="classcurriculumdisabled",
            display_name="停用课程学生",
            password_hash="test-hash",
            role="student",
            is_active=False,
        )
        classroom = Classroom(teacher_id=teacher.id, name="课程进度班")
        db.add_all([student_one, student_two, inactive_student, disabled_student, classroom])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=classroom.id, student_id=student_one.id),
                ClassroomMembership(classroom_id=classroom.id, student_id=student_two.id),
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=inactive_student.id,
                    status="left",
                ),
                ClassroomMembership(classroom_id=classroom.id, student_id=disabled_student.id),
            ]
        )
        lessons = list_lessons(None)
        beginner = [lesson for lesson in lessons if lesson["stage"] == "beginner"]
        assert len(beginner) >= 2
        db.add_all(
            [
                LessonProgress(user_id=student_one.id, lesson_id=beginner[0]["id"]),
                LessonProgress(user_id=student_one.id, lesson_id=beginner[1]["id"]),
                LessonProgress(user_id=student_two.id, lesson_id=beginner[0]["id"]),
                LessonProgress(user_id=inactive_student.id, lesson_id=beginner[0]["id"]),
                LessonProgress(user_id=disabled_student.id, lesson_id=beginner[0]["id"]),
            ]
        )
        db.commit()

        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum")
        assert response.status_code == 200
        payload = response.json()
        assert payload["classroom_id"] == str(classroom.id)
        assert payload["active_student_count"] == 2
        assert payload["total_lesson_count"] == len(lessons)
        assert payload["completed_lesson_marks"] == 3
        assert payload["completion_rate"] == round(3 / (len(lessons) * 2), 4)

        stages = {item["stage"]: item for item in payload["stages"]}
        beginner_summary = stages["beginner"]
        assert beginner_summary["stage_label"] == "入门级"
        assert beginner_summary["completed_lesson_marks"] == 3
        assert beginner_summary["completion_rate"] == round(3 / (len(beginner) * 2), 4)
        assert beginner_summary["students_completed_all_lessons"] == 0
        lessons_by_id = {item["lesson_id"]: item for item in beginner_summary["lessons"]}
        assert lessons_by_id[beginner[0]["id"]]["completed_student_count"] == 2
        assert lessons_by_id[beginner[0]["id"]]["completion_rate"] == 1.0
        assert lessons_by_id[beginner[1]["id"]]["completed_student_count"] == 1

        other_teacher = User(
            username="classcurriculumother",
            display_name="其他课程教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        forbidden = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum")
        assert forbidden.status_code == 404
    finally:
        cleanup(engine, db)


def test_teacher_classroom_curriculum_progress_returns_zeroes_for_empty_class():
    engine, db, teacher, client = setup_client("teacher", "classcurriculumemptyteacher")
    try:
        classroom = Classroom(teacher_id=teacher.id, name="空课程班")
        db.add(classroom)
        db.commit()

        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum")
        assert response.status_code == 200
        payload = response.json()
        assert payload["active_student_count"] == 0
        assert payload["completed_lesson_marks"] == 0
        assert payload["completion_rate"] == 0.0
        assert payload["stages"]
        assert all(stage["completion_rate"] == 0.0 for stage in payload["stages"])
        assert all(
            lesson["completion_rate"] == 0.0
            for stage in payload["stages"]
            for lesson in stage["lessons"]
        )
    finally:
        cleanup(engine, db)


def test_teacher_can_inspect_course_progress_only_for_active_students_in_owned_class():
    from app.lesson_content import list_lessons

    engine, db, teacher, client = setup_client("teacher", "classcurriculumdetailteacher")
    try:
        active_student = User(
            username="classcurriculumdetailactive",
            display_name="课程明细学生",
            password_hash="test-hash",
            role="student",
        )
        left_student = User(
            username="classcurriculumdetailleft",
            display_name="已退出学生",
            password_hash="test-hash",
            role="student",
        )
        disabled_student = User(
            username="classcurriculumdetaildisabled",
            display_name="已停用学生",
            password_hash="test-hash",
            role="student",
            is_active=False,
        )
        classroom = Classroom(teacher_id=teacher.id, name="课程明细班")
        db.add_all([active_student, left_student, disabled_student, classroom])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=classroom.id, student_id=active_student.id),
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=left_student.id,
                    status="left",
                ),
                ClassroomMembership(classroom_id=classroom.id, student_id=disabled_student.id),
            ]
        )
        lessons = list_lessons(None)
        completed_lesson = lessons[0]
        db.add(LessonProgress(user_id=active_student.id, lesson_id=completed_lesson["id"]))
        db.commit()

        response = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum/students/{active_student.id}"
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["student_id"] == str(active_student.id)
        assert payload["total_lesson_count"] == len(lessons)
        assert payload["completed_lesson_count"] == 1
        assert payload["completion_rate"] == round(1 / len(lessons), 4)
        completed = [item for item in payload["lessons"] if item["completed"]]
        assert len(completed) == 1
        assert completed[0]["lesson_id"] == completed_lesson["id"]
        assert completed[0]["completed_at"]

        for unavailable_student in (left_student, disabled_student):
            hidden = client.get(
                f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum/students/{unavailable_student.id}"
            )
            assert hidden.status_code == 404

        other_teacher = User(
            username="classcurriculumdetailother",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        forbidden = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum/students/{active_student.id}"
        )
        assert forbidden.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: active_student
        forbidden_student = client.get(
            f"/api/v1/teacher/classrooms/{classroom.id}/learning/curriculum/students/{active_student.id}"
        )
        assert forbidden_student.status_code == 403
    finally:
        cleanup(engine, db)


def test_adding_student_creates_attendance_for_upcoming_class_sessions(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "rosterscheduleadmin")
    try:
        teacher = User(
            username="rosterscheduleteacher",
            display_name="Roster Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username="rosterschedulestudent",
            display_name="Roster Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher, student])
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Roster Schedule Class")
        db.add(classroom)
        db.commit()

        starts = datetime(2027, 3, 1, 9, 0, tzinfo=UTC)
        scheduled = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Upcoming session",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert scheduled.status_code == 201
        session_id = UUID(scheduled.json()["id"])
        assert (
            db.scalar(select(LessonAttendance).where(LessonAttendance.session_id == session_id))
            is None
        )

        added = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/students",
            json={"student_id": str(student.id)},
        )
        assert added.status_code == 200
        attendance = db.scalar(
            select(LessonAttendance).where(
                LessonAttendance.session_id == session_id,
                LessonAttendance.student_id == student.id,
            )
        )
        assert attendance is not None
        assert attendance.status == "pending"

        membership = db.scalar(
            select(ClassroomMembership).where(
                ClassroomMembership.classroom_id == classroom.id,
                ClassroomMembership.student_id == student.id,
            )
        )
        membership.status = "left"
        db.commit()
        rejoined = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/students",
            json={"student_id": str(student.id)},
        )
        assert rejoined.status_code == 200
        assert (
            len(
                list(
                    db.scalars(
                        select(LessonAttendance).where(
                            LessonAttendance.session_id == session_id,
                            LessonAttendance.student_id == student.id,
                        )
                    )
                )
            )
            == 1
        )
    finally:
        cleanup(engine, db)


def test_adding_student_rejects_overlapping_upcoming_class_sessions(monkeypatch):
    monkeypatch.setattr("app.classroom_routes._require_origin_and_csrf", lambda request: None)
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "rosterconflictadmin")
    try:
        teacher_one = User(
            username="rosterconflictteacherone",
            display_name="Teacher One",
            password_hash="test-hash",
            role="teacher",
        )
        teacher_two = User(
            username="rosterconflictteachertwo",
            display_name="Teacher Two",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username="rosterconflictstudent",
            display_name="Conflict Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher_one, teacher_two, student])
        db.flush()
        target_class = Classroom(teacher_id=teacher_one.id, name="Target Class")
        current_class = Classroom(teacher_id=teacher_two.id, name="Current Class")
        db.add_all([target_class, current_class])
        db.flush()
        db.add(
            ClassroomMembership(
                classroom_id=current_class.id,
                student_id=student.id,
                status="active",
            )
        )
        db.commit()

        starts = datetime(2027, 3, 2, 9, 0, tzinfo=UTC)
        target_session = client.post(
            f"/api/v1/teacher/classrooms/{target_class.id}/lesson-sessions",
            json={
                "title": "Target session",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        current_session = client.post(
            f"/api/v1/teacher/classrooms/{current_class.id}/lesson-sessions",
            json={
                "title": "Existing overlapping session",
                "starts_at": (starts + timedelta(minutes=30)).isoformat(),
                "ends_at": (starts + timedelta(minutes=90)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert target_session.status_code == 201
        assert current_session.status_code == 201

        added = client.post(
            f"/api/v1/teacher/classrooms/{target_class.id}/students",
            json={"student_id": str(student.id)},
        )
        assert added.status_code == 409
        assert "overlapping lesson" in added.json()["detail"].lower()
        assert (
            db.scalar(
                select(ClassroomMembership).where(
                    ClassroomMembership.classroom_id == target_class.id,
                    ClassroomMembership.student_id == student.id,
                )
            )
            is None
        )
        assert (
            db.scalar(
                select(LessonAttendance).where(
                    LessonAttendance.session_id == UUID(target_session.json()["id"]),
                    LessonAttendance.student_id == student.id,
                )
            )
            is None
        )
    finally:
        cleanup(engine, db)
