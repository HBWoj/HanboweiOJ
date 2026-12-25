from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.contest_routes import _contestant_alias, _spreadsheet_safe_text
from app.db import Base, get_db
from app.domain_models import (
    Classroom,
    ClassroomMembership,
    Contest,
    ContestParticipant,
    ContestProblem,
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


def contest_payload(mode="oi", scoring_config=None):
    now = datetime.now(UTC)
    return {
        "title": "周末训练赛",
        "description": "基础算法练习",
        "mode": mode,
        "starts_at": (now + timedelta(hours=1)).isoformat(),
        "ends_at": (now + timedelta(hours=3)).isoformat(),
        "penalty_minutes": 20,
        "freeze_minutes": 10,
        "is_public": True,
        "scoring_config": scoring_config or {},
    }


def create_published_problem(db: Session, teacher: User) -> ProblemVersion:
    problem = Problem(
        slug="contest-problem",
        title="竞赛题目",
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
    )
    db.add(version)
    db.commit()
    return version


def test_teacher_can_create_contest_add_problem_and_schedule(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "contestteacher")
    try:
        version = create_published_problem(db, teacher)
        created = client.post("/api/v1/contests", json=contest_payload())
        assert created.status_code == 201
        assert created.json()["scoring_version"] == "1"
        contest_id = created.json()["id"]
        assert created.json()["status"] == "draft"

        added = client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
                "partial_score_enabled": True,
            },
        )
        assert added.status_code == 201

        scheduled = client.post(f"/api/v1/contests/{contest_id}/schedule")
        assert scheduled.status_code == 200
        assert scheduled.json()["status"] == "scheduled"
        contest = db.get(Contest, UUID(contest_id))
        assert contest is not None
        assert contest.status == "scheduled"
    finally:
        cleanup(engine, db)


def test_contest_rejects_published_version_of_archived_problem(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "archivedcontestteacher")
    try:
        problem = Problem(
            slug="archived-contest-problem",
            title="已归档题目",
            owner_id=teacher.id,
            status="archived",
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
        )
        db.add(version)
        db.commit()

        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        response = client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
                "partial_score_enabled": True,
            },
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "Only published problems can be used."
    finally:
        cleanup(engine, db)


def test_contest_owner_can_invite_all_active_classroom_students(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "classinviteowner")
    try:
        students = [
            User(
                username="classinvite001",
                display_name="学生一",
                password_hash="test-hash",
                role="student",
            ),
            User(
                username="classinvite002",
                display_name="学生二",
                password_hash="test-hash",
                role="student",
            ),
        ]
        inactive_account = User(
            username="classinvite003",
            display_name="停用账号",
            password_hash="test-hash",
            role="student",
            is_active=False,
        )
        inactive_membership_student = User(
            username="classinvite004",
            display_name="已退出班级",
            password_hash="test-hash",
            role="student",
        )
        disqualified_student = User(
            username="classinvite005",
            display_name="已取消资格",
            password_hash="test-hash",
            role="student",
        )
        classroom = Classroom(teacher_id=teacher.id, name="周末训练班", status="active")
        db.add_all(
            [
                *students,
                inactive_account,
                inactive_membership_student,
                disqualified_student,
                classroom,
            ]
        )
        db.flush()
        db.add_all(
            [
                *[
                    ClassroomMembership(
                        classroom_id=classroom.id,
                        student_id=student.id,
                        status="active",
                    )
                    for student in students
                ],
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=inactive_account.id,
                    status="active",
                ),
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=inactive_membership_student.id,
                    status="left",
                ),
                ClassroomMembership(
                    classroom_id=classroom.id,
                    student_id=disqualified_student.id,
                    status="active",
                ),
            ]
        )
        db.commit()

        payload = contest_payload()
        payload["is_public"] = False
        created = client.post("/api/v1/contests", json=payload)
        contest_id = created.json()["id"]
        db.add(
            ContestParticipant(
                contest_id=UUID(contest_id),
                user_id=disqualified_student.id,
                status="disqualified",
            )
        )
        db.commit()
        response = client.post(
            f"/api/v1/contests/{contest_id}/classrooms",
            json={"classroom_id": str(classroom.id)},
        )
        assert response.status_code == 200
        assert response.json()["invited_count"] == 2
        assert response.json()["already_registered_count"] == 0
        assert response.json()["disqualified_count"] == 1
        assert db.query(ContestParticipant).filter_by(contest_id=UUID(contest_id)).count() == 3

        repeated = client.post(
            f"/api/v1/contests/{contest_id}/classrooms",
            json={"classroom_id": str(classroom.id)},
        )
        assert repeated.status_code == 200
        assert repeated.json()["invited_count"] == 0
        assert repeated.json()["already_registered_count"] == 2
        assert repeated.json()["disqualified_count"] == 1
    finally:
        cleanup(engine, db)


def test_teacher_cannot_invite_another_teachers_classroom(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "classinviteowner2")
    try:
        other_teacher = User(
            username="classinviteother",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.flush()
        classroom = Classroom(
            teacher_id=other_teacher.id,
            name="其他教师的班级",
            status="active",
        )
        db.add(classroom)
        db.commit()

        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        response = client.post(
            f"/api/v1/contests/{contest_id}/classrooms",
            json={"classroom_id": str(classroom.id)},
        )
        assert response.status_code == 404
        assert db.query(ContestParticipant).filter_by(contest_id=UUID(contest_id)).count() == 0
    finally:
        cleanup(engine, db)


def test_teacher_sees_public_scheduled_contests_but_not_other_public_drafts():
    engine, db, teacher, client = setup_client("teacher", "contestvisibilityteacher")
    try:
        other_teacher = User(
            username="contestvisibilityother",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.flush()
        now = datetime.now(UTC)
        own_draft = Contest(
            created_by=teacher.id,
            title="自己的草稿",
            status="draft",
            starts_at=now + timedelta(hours=1),
            ends_at=now + timedelta(hours=2),
            is_public=True,
        )
        other_draft = Contest(
            created_by=other_teacher.id,
            title="其他教师的公开草稿",
            status="draft",
            starts_at=now + timedelta(hours=1),
            ends_at=now + timedelta(hours=2),
            is_public=True,
        )
        public_scheduled = Contest(
            created_by=other_teacher.id,
            title="已发布的公开比赛",
            status="scheduled",
            starts_at=now + timedelta(hours=1),
            ends_at=now + timedelta(hours=2),
            is_public=True,
        )
        db.add_all([own_draft, other_draft, public_scheduled])
        db.commit()

        response = client.get("/api/v1/contests")

        assert response.status_code == 200
        visible_titles = {item["title"] for item in response.json()}
        assert visible_titles == {"自己的草稿", "已发布的公开比赛"}
    finally:
        cleanup(engine, db)


def test_student_can_register_and_view_initial_leaderboard(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "registerteacher")
    try:
        version = create_published_problem(db, teacher)
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="registerstudent",
            display_name="参赛学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student
        received_at = datetime.now(UTC)
        monkeypatch.setattr("app.contest_routes._now", lambda: received_at)

        registered = client.post(f"/api/v1/contests/{contest_id}/register")
        assert registered.status_code == 201
        assert registered.json()["status"] == "registered"
        participant = db.query(ContestParticipant).one()
        registered_at = (
            participant.registered_at.replace(tzinfo=UTC)
            if participant.registered_at.tzinfo is None
            else participant.registered_at
        )
        assert registered_at == received_at

        db.add(
            Submission(
                user_id=student.id,
                problem_version_id=version.id,
                contest_id=UUID(contest_id),
                language="cpp17",
                source_code="int main() { return 0; }",
                status="accepted",
                score=100,
            )
        )
        db.commit()
        statements = []

        def capture_statement(_connection, _cursor, statement, _parameters, _context, _many):
            if "FROM submissions" in statement:
                statements.append(statement)

        event.listen(engine, "before_cursor_execute", capture_statement)
        leaderboard = client.get(f"/api/v1/contests/{contest_id}/leaderboard")
        event.remove(engine, "before_cursor_execute", capture_statement)
        assert leaderboard.status_code == 200
        assert len(statements) == 1
        assert "source_code" not in statements[0]
        assert leaderboard.json()[0]["display_name"].startswith("选手-")
        assert leaderboard.json()[0]["display_name"] != "参赛学生"
        assert "user_id" not in leaderboard.json()[0]
        assert leaderboard.json()[0]["rank"] == 1
        assert leaderboard.json()[0]["total_score"] == 0
        assert leaderboard.json()[0]["problem_scores"] == [
            {
                "contest_problem_id": str(db.query(ContestProblem).one().id),
                "label": "A",
                "score": 0,
                "max_score": 100,
                "solved": False,
                "attempts": 0,
                "penalty_seconds": 0,
            }
        ]
        assert db.query(ContestParticipant).count() == 1
    finally:
        cleanup(engine, db)


def test_public_contest_registration_closes_at_exact_start(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "exactstartteacher")
    try:
        version = create_published_problem(db, teacher)
        payload = contest_payload()
        starts_at = datetime.fromisoformat(payload["starts_at"])
        created = client.post("/api/v1/contests", json=payload)
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="exactstartstudent",
            display_name="边界报名学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        monkeypatch.setattr("app.contest_routes._now", lambda: starts_at)
        at_start = client.post(f"/api/v1/contests/{contest_id}/register")
        assert at_start.status_code == 409
        assert db.query(ContestParticipant).count() == 0

        received_at = starts_at - timedelta(microseconds=1)
        monkeypatch.setattr("app.contest_routes._now", lambda: received_at)
        before_start = client.post(f"/api/v1/contests/{contest_id}/register")
        assert before_start.status_code == 201
        participant = db.query(ContestParticipant).one()
        registered_at = (
            participant.registered_at.replace(tzinfo=UTC)
            if participant.registered_at.tzinfo is None
            else participant.registered_at
        )
        assert registered_at == received_at
    finally:
        cleanup(engine, db)


def test_disqualified_student_cannot_self_register_again(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "disqualifiedregisterteacher")
    try:
        version = create_published_problem(db, teacher)
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="disqualifiedregisterstudent",
            display_name="已取消资格的学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(
            ContestParticipant(
                contest_id=UUID(contest_id),
                user_id=student.id,
                status="disqualified",
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        response = client.post(f"/api/v1/contests/{contest_id}/register")

        assert response.status_code == 409
        assert db.query(ContestParticipant).one().status == "disqualified"
    finally:
        cleanup(engine, db)


def test_contest_owner_disqualification_records_actor_time_and_reason(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "disqualificationauditteacher")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        student = User(
            username="disqualificationauditstudent",
            display_name="竞赛学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        participant = ContestParticipant(
            contest_id=UUID(contest_id),
            user_id=student.id,
            status="registered",
        )
        db.add(participant)
        db.commit()

        response = client.post(
            f"/api/v1/contests/{contest_id}/participants/{student.id}/disqualify",
            json={"reason": "违反比赛规则，经核实取消资格。"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "disqualified"
        stored = db.query(ContestParticipant).one()
        assert stored.status == "disqualified"
        assert stored.disqualified_by == teacher.id
        assert stored.disqualified_at is not None
        assert stored.disqualification_reason == "违反比赛规则，经核实取消资格。"

        repeated = client.post(
            f"/api/v1/contests/{contest_id}/participants/{student.id}/disqualify",
            json={"reason": "重复操作不应覆盖原记录。"},
        )
        assert repeated.status_code == 200
        assert repeated.json()["reason"] == "违反比赛规则，经核实取消资格。"

        participants = client.get(f"/api/v1/contests/{contest_id}/participants")
        assert participants.status_code == 200
        row = participants.json()[0]
        assert row["disqualified_by"] == str(teacher.id)
        assert row["disqualified_by_name"] == "disqualificationauditteacher"
        assert row["disqualification_reason"] == "违反比赛规则，经核实取消资格。"
        assert row["disqualified_at"] is not None
    finally:
        cleanup(engine, db)


def test_non_owner_teacher_cannot_disqualify_contestant(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, owner, client = setup_client("teacher", "disqualificationowner")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        student = User(
            username="disqualificationtarget",
            display_name="竞赛学生",
            password_hash="test-hash",
            role="student",
        )
        other_teacher = User(
            username="disqualificationoutsider",
            display_name="其他教师",
            password_hash="test-hash",
            role="teacher",
        )
        db.add_all([student, other_teacher])
        db.flush()
        db.add(
            ContestParticipant(
                contest_id=UUID(contest_id),
                user_id=student.id,
                status="registered",
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher
        rejected = client.post(
            f"/api/v1/contests/{contest_id}/participants/{student.id}/disqualify",
            json={"reason": "不应拥有此操作权限。"},
        )
        assert rejected.status_code == 404
        assert db.query(ContestParticipant).one().status == "registered"
        assert db.query(ContestParticipant).one().disqualified_by is None
    finally:
        cleanup(engine, db)


def test_withdrawn_student_rejoining_contest_refreshes_registration_time(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "withdrawnregisterteacher")
    try:
        version = create_published_problem(db, _teacher)
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="withdrawnregisterstudent",
            display_name="重新报名学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(
            ContestParticipant(
                contest_id=UUID(contest_id),
                user_id=student.id,
                status="withdrawn",
                registered_at=datetime(2020, 1, 1, tzinfo=UTC),
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        response = client.post(f"/api/v1/contests/{contest_id}/register")

        assert response.status_code == 201
        participant = db.query(ContestParticipant).one()
        assert participant.status == "registered"
        assert participant.registered_at.year > 2020
    finally:
        cleanup(engine, db)


def test_reinviting_registered_student_preserves_original_registration_time(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "idempotentinviteteacher")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        student = User(
            username="idempotentinvitee",
            display_name="已报名学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()

        first = client.post(
            f"/api/v1/contests/{contest_id}/participants",
            json={"student_id": str(student.id)},
        )
        assert first.status_code == 201
        participant = db.query(ContestParticipant).one()
        original_time = datetime(2020, 1, 1, tzinfo=UTC)
        participant.registered_at = original_time
        db.commit()

        second = client.post(
            f"/api/v1/contests/{contest_id}/participants",
            json={"student_id": str(student.id)},
        )

        assert second.status_code == 201
        db.refresh(participant)
        assert participant.status == "registered"
        assert participant.registered_at.year == 2020
    finally:
        cleanup(engine, db)


def test_student_cannot_view_private_or_unregistered_contest(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "privatecontestteacher")
    try:
        private_payload = contest_payload()
        private_payload["is_public"] = False
        created = client.post("/api/v1/contests", json=private_payload)
        contest_id = created.json()["id"]
        contest = db.get(Contest, UUID(contest_id))
        contest.status = "scheduled"
        db.commit()

        student = User(
            username="privateconteststudent",
            display_name="Private Contest Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        assert client.post(f"/api/v1/contests/{contest_id}/register").status_code == 404
        assert client.get(f"/api/v1/contests/{contest_id}/leaderboard").status_code == 404
    finally:
        cleanup(engine, db)


def test_custom_contest_requires_valid_ranking_configuration(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "customcontestteacher")
    try:
        invalid = client.post(
            "/api/v1/contests",
            json=contest_payload(mode="custom", scoring_config={"rank_by": ["unknown"]}),
        )
        assert invalid.status_code == 422

        valid = client.post(
            "/api/v1/contests",
            json=contest_payload(
                mode="custom",
                scoring_config={"rank_by": ["total_score", "penalty_seconds"]},
            ),
        )
        assert valid.status_code == 201
        assert valid.json()["mode"] == "custom"
    finally:
        cleanup(engine, db)


def test_acm_contest_rejects_partial_scoring_problem(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "acmcontestteacher")
    try:
        version = create_published_problem(db, teacher)
        created = client.post("/api/v1/contests", json=contest_payload(mode="acm"))
        contest_id = created.json()["id"]
        response = client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
                "partial_score_enabled": True,
            },
        )
        assert response.status_code == 422
    finally:
        cleanup(engine, db)


def test_contest_rejects_naive_or_reversed_time_window(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "contesttimeteacher")
    try:
        payload = contest_payload()
        payload["starts_at"] = "2026-12-03T10:00:00"
        response = client.post("/api/v1/contests", json=payload)
        assert response.status_code == 422

        now = datetime.now(UTC)
        payload = contest_payload()
        payload["starts_at"] = (now + timedelta(hours=3)).isoformat()
        payload["ends_at"] = (now + timedelta(hours=1)).isoformat()
        response = client.post("/api/v1/contests", json=payload)
        assert response.status_code == 422
    finally:
        cleanup(engine, db)


def test_contest_problem_statement_is_hidden_until_start_for_registered_students(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "statementcontestteacher")
    try:
        version = create_published_problem(db, teacher)
        created = client.post("/api/v1/contests", json=contest_payload())
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="statementconteststudent",
            display_name="参赛选手",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student
        client.post(f"/api/v1/contests/{contest_id}/register")

        early = client.get(f"/api/v1/contests/{contest_id}/problems")
        assert early.status_code == 409

        contest = db.get(Contest, UUID(contest_id))
        contest.starts_at = datetime.now(UTC) - timedelta(minutes=1)
        contest.status = "running"
        db.commit()

        during = client.get(f"/api/v1/contests/{contest_id}/problems")
        assert during.status_code == 200
        assert during.json()[0]["label"] == "A"
        assert during.json()[0]["statement_md"] == "题目内容"
    finally:
        cleanup(engine, db)


def test_custom_contest_leaderboard_preserves_partial_scores_and_integer_penalties():
    engine, db, teacher, client = setup_client("teacher", "custompenaltyteacher")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        starts_at = now - timedelta(minutes=10)
        contest = Contest(
            created_by=teacher.id,
            title="自定义计分与罚时",
            mode="custom",
            status="running",
            starts_at=starts_at,
            ends_at=now + timedelta(hours=1),
            penalty_minutes=5,
            freeze_minutes=0,
            is_public=True,
            scoring_config={"rank_by": ["total_score", "penalty_seconds"]},
        )
        db.add(contest)
        db.flush()
        db.add(
            ContestProblem(
                contest_id=contest.id,
                problem_version_id=version.id,
                display_order=1,
                label="A",
                max_score=100,
                partial_score_enabled=True,
            )
        )
        alice = User(
            username="custompartialstudent",
            display_name="部分分选手",
            password_hash="test-hash",
            role="student",
        )
        bob = User(
            username="custompenaltystudent",
            display_name="罚时选手",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([alice, bob])
        db.flush()
        db.add_all(
            [
                ContestParticipant(contest_id=contest.id, user_id=alice.id),
                ContestParticipant(contest_id=contest.id, user_id=bob.id),
                Submission(
                    user_id=alice.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer",
                    score=40,
                    created_at=starts_at + timedelta(seconds=70, microseconds=500_000),
                ),
                Submission(
                    user_id=bob.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="wrong_answer",
                    score=0,
                    created_at=starts_at + timedelta(seconds=60, microseconds=500_000),
                ),
                Submission(
                    user_id=bob.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() { return 0; }",
                    status="accepted",
                    score=100,
                    created_at=starts_at + timedelta(seconds=120, microseconds=500_000),
                ),
            ]
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: alice

        response = client.get(f"/api/v1/contests/{contest.id}/leaderboard")

        assert response.status_code == 200
        standings = response.json()
        assert standings[0]["total_score"] == 100
        assert standings[0]["penalty_seconds"] == 420
        assert standings[0]["problem_scores"][0]["score"] == 100
        assert standings[0]["problem_scores"][0]["penalty_seconds"] == 420
        assert standings[1]["total_score"] == 40
        assert standings[1]["problem_scores"][0]["score"] == 40
        assert standings[1]["problem_scores"][0]["solved"] is False
    finally:
        cleanup(engine, db)


def test_oi_contest_can_disable_partial_scoring():
    engine, db, teacher, client = setup_client("teacher", "allornothingteacher")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="全有或全无计分",
            mode="oi",
            status="running",
            starts_at=now - timedelta(minutes=10),
            ends_at=now + timedelta(hours=1),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=True,
        )
        db.add(contest)
        db.flush()
        contest_problem = ContestProblem(
            contest_id=contest.id,
            problem_version_id=version.id,
            display_order=1,
            label="A",
            max_score=100,
            partial_score_enabled=False,
        )
        student = User(
            username="allornothingstudent",
            display_name="部分分选手",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([contest_problem, student])
        db.flush()
        db.add(ContestParticipant(contest_id=contest.id, user_id=student.id))
        db.add(
            Submission(
                user_id=student.id,
                problem_version_id=version.id,
                contest_id=contest.id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status="wrong_answer",
                score=75,
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        response = client.get(f"/api/v1/contests/{contest.id}/leaderboard")
        assert response.status_code == 200
        assert response.json()[0]["total_score"] == 0
    finally:
        cleanup(engine, db)


def test_oi_leaderboard_includes_best_partial_score_per_problem():
    engine, db, teacher, client = setup_client("teacher", "partialbreakdownt")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="部分分排行榜",
            mode="oi",
            status="running",
            starts_at=now - timedelta(minutes=10),
            ends_at=now + timedelta(hours=1),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=True,
        )
        db.add(contest)
        db.flush()
        contest_problem = ContestProblem(
            contest_id=contest.id,
            problem_version_id=version.id,
            display_order=1,
            label="A",
            max_score=100,
            partial_score_enabled=True,
        )
        student = User(
            username="partialbreakdownstudent",
            display_name="部分分学生",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([contest_problem, student])
        db.flush()
        db.add(ContestParticipant(contest_id=contest.id, user_id=student.id))
        db.add(
            Submission(
                user_id=student.id,
                problem_version_id=version.id,
                contest_id=contest.id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status="wrong_answer",
                score=65,
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        response = client.get(f"/api/v1/contests/{contest.id}/leaderboard")
        assert response.status_code == 200
        standing = response.json()[0]
        assert standing["total_score"] == 65
        assert standing["problem_scores"][0]["score"] == 65
        assert standing["problem_scores"][0]["attempts"] == 1
        assert standing["problem_scores"][0]["solved"] is False
    finally:
        cleanup(engine, db)


def test_leaderboard_excludes_submission_at_contest_end_boundary():
    engine, db, teacher, client = setup_client("teacher", "endboundaryteacher")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="结束边界测试",
            mode="oi",
            status="running",
            starts_at=now - timedelta(minutes=10),
            ends_at=now + timedelta(minutes=10),
            penalty_minutes=20,
            freeze_minutes=0,
            is_public=True,
        )
        db.add(contest)
        db.flush()
        db.add(
            ContestProblem(
                contest_id=contest.id,
                problem_version_id=version.id,
                display_order=1,
                label="A",
                max_score=100,
                partial_score_enabled=True,
            )
        )
        student = User(
            username="endboundarystudent",
            display_name="结束边界学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(ContestParticipant(contest_id=contest.id, user_id=student.id))
        db.add(
            Submission(
                user_id=student.id,
                problem_version_id=version.id,
                contest_id=contest.id,
                language="cpp17",
                source_code="int main() { return 0; }",
                status="accepted",
                score=100,
                created_at=contest.ends_at,
            )
        )
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: student

        response = client.get(f"/api/v1/contests/{contest.id}/leaderboard")
        assert response.status_code == 200
        assert response.json()[0]["total_score"] == 0
        assert response.json()[0]["problem_scores"][0]["attempts"] == 0
    finally:
        cleanup(engine, db)


def test_disqualified_contestant_is_excluded_from_leaderboard():
    engine, db, teacher, client = setup_client("teacher", "disqualifiedscoreteacher")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="取消资格排行榜测试",
            mode="oi",
            status="running",
            starts_at=now - timedelta(minutes=10),
            ends_at=now + timedelta(hours=1),
            is_public=True,
        )
        registered = User(
            username="eligiblecontestant",
            display_name="有效参赛者",
            password_hash="test-hash",
            role="student",
        )
        disqualified = User(
            username="disqualifiedcontestant",
            display_name="已取消资格",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([contest, registered, disqualified])
        db.flush()
        db.add(
            ContestProblem(
                contest_id=contest.id,
                problem_version_id=version.id,
                display_order=1,
                label="A",
                max_score=100,
                partial_score_enabled=True,
            )
        )
        db.add_all(
            [
                ContestParticipant(
                    contest_id=contest.id,
                    user_id=registered.id,
                    status="registered",
                ),
                ContestParticipant(
                    contest_id=contest.id,
                    user_id=disqualified.id,
                    status="disqualified",
                ),
                Submission(
                    user_id=registered.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() {}",
                    status="accepted",
                    score=100,
                    created_at=now,
                ),
                Submission(
                    user_id=disqualified.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() {}",
                    status="accepted",
                    score=100,
                    created_at=now,
                ),
            ]
        )
        db.commit()

        response = client.get(f"/api/v1/contests/{contest.id}/leaderboard")

        assert response.status_code == 200
        assert [row["display_name"] for row in response.json()] == ["有效参赛者"]
    finally:
        cleanup(engine, db)


def test_contest_freeze_hides_recent_submissions_from_participants():
    engine, db, teacher, client = setup_client("teacher", "freezescoreteacher")
    try:
        version = create_published_problem(db, teacher)
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="冻结榜测试",
            mode="oi",
            status="running",
            starts_at=now - timedelta(hours=1),
            ends_at=now + timedelta(minutes=10),
            penalty_minutes=20,
            freeze_minutes=30,
            is_public=True,
        )
        db.add(contest)
        db.flush()
        db.add(
            ContestProblem(
                contest_id=contest.id,
                problem_version_id=version.id,
                display_order=1,
                label="A",
                max_score=100,
                partial_score_enabled=True,
            )
        )
        student = User(
            username="freezescorestudent",
            display_name="冻结榜学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(ContestParticipant(contest_id=contest.id, user_id=student.id))
        db.add_all(
            [
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() {}",
                    status="wrong_answer",
                    score=50,
                    created_at=now - timedelta(hours=1),
                ),
                Submission(
                    user_id=student.id,
                    problem_version_id=version.id,
                    contest_id=contest.id,
                    language="cpp17",
                    source_code="int main() {}",
                    status="accepted",
                    score=100,
                    created_at=now - timedelta(minutes=5),
                ),
            ]
        )
        db.commit()

        app.dependency_overrides[get_authenticated_user] = lambda: student
        participant_view = client.get(f"/api/v1/contests/{contest.id}/leaderboard")
        assert participant_view.status_code == 200
        assert participant_view.json()[0]["total_score"] == 50
        assert participant_view.json()[0]["display_name"].startswith("选手-")
        assert "user_id" not in participant_view.json()[0]

        app.dependency_overrides[get_authenticated_user] = lambda: teacher
        owner_view = client.get(f"/api/v1/contests/{contest.id}/leaderboard")
        assert owner_view.status_code == 200
        assert owner_view.json()[0]["total_score"] == 100
        assert owner_view.json()[0]["display_name"] == "冻结榜学生"
    finally:
        cleanup(engine, db)


def test_teacher_can_invite_students_to_private_contest(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "privateinviteowner")
    try:
        version = create_published_problem(db, teacher)
        payload = contest_payload()
        payload["is_public"] = False
        created = client.post("/api/v1/contests", json=payload)
        contest_id = created.json()["id"]
        client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        client.post(f"/api/v1/contests/{contest_id}/schedule")

        student = User(
            username="privateinvitee",
            display_name="受邀学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()

        invited = client.post(
            f"/api/v1/contests/{contest_id}/participants",
            json={"student_id": str(student.id)},
        )
        assert invited.status_code == 201
        assert invited.json()["username"] == "privateinvitee"
        roster = client.get(f"/api/v1/contests/{contest_id}/participants")
        assert roster.status_code == 200
        assert [item["username"] for item in roster.json()] == ["privateinvitee"]

        app.dependency_overrides[get_authenticated_user] = lambda: student
        hidden_roster = client.get(f"/api/v1/contests/{contest_id}/participants")
        assert hidden_roster.status_code == 403
        visible = client.get("/api/v1/contests")
        assert any(item["id"] == contest_id for item in visible.json())
        leaderboard = client.get(f"/api/v1/contests/{contest_id}/leaderboard")
        assert leaderboard.status_code == 200
        assert leaderboard.json()[0]["display_name"].startswith("选手-")

        public_registration = client.post(f"/api/v1/contests/{contest_id}/register")
        assert public_registration.status_code == 404

        participant = (
            db.query(ContestParticipant)
            .filter_by(contest_id=UUID(contest_id), user_id=student.id)
            .one()
        )
        participant.status = "disqualified"
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: teacher
        reinvite = client.post(
            f"/api/v1/contests/{contest_id}/participants",
            json={"student_id": str(student.id)},
        )
        assert reinvite.status_code == 409
    finally:
        cleanup(engine, db)


def test_contestant_alias_is_stable_but_scoped_to_each_contest():
    user_id = UUID("12345678-1234-5678-1234-567812345678")
    first_contest = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
    second_contest = UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")

    first_alias = _contestant_alias(first_contest, user_id)

    assert first_alias == _contestant_alias(first_contest, user_id)
    assert first_alias != _contestant_alias(second_contest, user_id)
    assert str(user_id) not in first_alias


def test_withdrawn_student_cannot_view_private_contest_or_leaderboard(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "withdrawnprivateowner")
    try:
        version = create_published_problem(db, teacher)
        payload = contest_payload()
        payload["is_public"] = False
        created = client.post("/api/v1/contests", json=payload)
        assert created.status_code == 201
        contest_id = created.json()["id"]
        added = client.post(
            f"/api/v1/contests/{contest_id}/problems",
            json={
                "problem_version_id": str(version.id),
                "display_order": 1,
                "label": "A",
                "max_score": 100,
            },
        )
        assert added.status_code == 201
        scheduled = client.post(f"/api/v1/contests/{contest_id}/schedule")
        assert scheduled.status_code == 200

        student = User(
            username="withdrawnprivateuser",
            display_name="已退赛学生",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        participant = ContestParticipant(
            contest_id=UUID(contest_id),
            user_id=student.id,
            status="withdrawn",
        )
        db.add(participant)
        db.commit()

        app.dependency_overrides[get_authenticated_user] = lambda: student
        contests = client.get("/api/v1/contests")
        assert contests.status_code == 200
        assert all(item["id"] != contest_id for item in contests.json())

        leaderboard = client.get(f"/api/v1/contests/{contest_id}/leaderboard")
        assert leaderboard.status_code == 404

        app.dependency_overrides[get_authenticated_user] = lambda: teacher
        owner_view = client.get(f"/api/v1/contests/{contest_id}/leaderboard")
        assert owner_view.status_code == 200
    finally:
        cleanup(engine, db)


def test_contest_leaderboard_fails_closed_for_unknown_scoring_version(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "contestversionteacher")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        assert created.status_code == 201
        contest_id = UUID(created.json()["id"])
        contest = db.get(Contest, contest_id)
        assert contest is not None
        contest.scoring_version = "future"
        db.commit()

        response = client.get(f"/api/v1/contests/{contest_id}/leaderboard")
        assert response.status_code == 409
        assert response.json()["detail"] == "Contest scoring version is not supported."
    finally:
        cleanup(engine, db)



def test_contest_owner_can_export_excel_friendly_leaderboard_csv(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "contestcsvteacher")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        assert created.status_code == 201
        contest_id = UUID(created.json()["id"])
        student = User(
            username="contestcsvstudent",
            display_name="=1+1",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        db.add(
            ContestParticipant(
                contest_id=contest_id,
                user_id=student.id,
                status="registered",
                registered_at=datetime.now(UTC),
            )
        )
        db.commit()

        response = client.get(f"/api/v1/contests/{contest_id}/leaderboard.csv")

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/csv")
        assert f'contest-{contest_id}-leaderboard.csv' in response.headers[
            "content-disposition"
        ]
        assert response.content.startswith(bytes.fromhex("efbbbf"))
        assert "排名,选手,总分,解题数,罚时（秒）".encode() in response.content
        assert b"'=1+1" in response.content
    finally:
        cleanup(engine, db)



def test_contest_leaderboard_csv_is_hidden_from_non_owner_teacher(monkeypatch):
    monkeypatch.setattr("app.contest_routes._require_origin_and_csrf", lambda request: None)
    engine, db, owner, client = setup_client("teacher", "contestcsvowner")
    try:
        created = client.post("/api/v1/contests", json=contest_payload())
        assert created.status_code == 201
        contest_id = created.json()["id"]
        assert owner.role == "teacher"
        other_teacher = User(
            username="contestcsvother",
            display_name="Other teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(other_teacher)
        db.commit()
        app.dependency_overrides[get_authenticated_user] = lambda: other_teacher

        response = client.get(f"/api/v1/contests/{contest_id}/leaderboard.csv")

        assert response.status_code == 404
    finally:
        cleanup(engine, db)


def test_csv_formula_guard_trims_actual_leading_whitespace():
    assert _spreadsheet_safe_text("  =1+1") == "'  =1+1"
    assert _spreadsheet_safe_text("\t+1+1") == "'\t+1+1"
    assert _spreadsheet_safe_text("\n@SUM(A1:A2)") == "'\n@SUM(A1:A2)"
    assert _spreadsheet_safe_text("ordinary text") == "ordinary text"
