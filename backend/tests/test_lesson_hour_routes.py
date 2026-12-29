from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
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


def add_package_balance(db, account, actor, units: int, expires_at=None):
    package = LessonHourPackage(
        account_id=account.id,
        title="Test package",
        total_units=units,
        source_type="gift",
        note="test fixture",
        expires_at=expires_at,
        created_by=actor.id,
    )
    db.add(package)
    db.flush()
    db.add(LessonHourPackageBalance(package_id=package.id, remaining_units=units))
    db.flush()
    return package


def cleanup(engine, db):
    app.dependency_overrides.clear()
    db.close()
    engine.dispose()


def test_balance_read_separates_expired_pending_minutes_from_spendable_balance():
    from datetime import UTC, datetime, timedelta

    engine, db, admin, client = setup_client("admin", "hourbalancevisibility")
    try:
        student = User(
            username="hourbalancesubject",
            display_name="Hour Balance Subject",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        account = LessonHourAccount(student_id=student.id, balance_units=75)
        db.add(account)
        db.flush()
        expired_package = add_package_balance(
            db, account, admin, 30, expires_at=datetime.now(UTC) - timedelta(days=1)
        )
        active_package = add_package_balance(
            db, account, admin, 45, expires_at=datetime.now(UTC) + timedelta(days=1)
        )
        db.commit()

        response = client.get(f"/api/v1/students/{student.id}/lesson-hours")

        assert response.status_code == 200
        payload = response.json()
        assert payload["balance_units"] == 75
        assert payload["available_balance_units"] == 45
        assert payload["expired_pending_units"] == 30
        balances = {item["id"]: item["remaining_units"] for item in payload["packages"]}
        assert balances[str(expired_package.id)] == 30
        assert balances[str(active_package.id)] == 45
        # A read must not silently mutate the append-only ledger or settle expiry.
        assert list(db.scalars(select(LessonHourLedger))) == []
        assert db.get(LessonHourAccount, account.id).balance_units == 75
    finally:
        cleanup(engine, db)


def test_admin_grants_package_and_duplicate_request_is_idempotent(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "houradmin")
    try:
        student = User(
            username="hourstudent",
            display_name="Hour Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.commit()
        payload = {
            "title": "C++ 基础课时包",
            "units": 12,
            "source_type": "purchase_record",
            "note": "线下登记",
            "expires_at": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
            "idempotency_key": "order-lesson-hours-001",
        }

        first = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages", json=payload
        )
        assert first.status_code == 201
        assert first.json()["balance_units"] == 12
        assert first.json()["replayed"] is False
        first_grant_ledger = db.scalar(
            select(LessonHourLedger).where(
                LessonHourLedger.idempotency_key == payload["idempotency_key"]
            )
        )
        first_grant_allocations = list(
            db.scalars(
                select(LessonHourLedgerAllocation).where(
                    LessonHourLedgerAllocation.ledger_id == first_grant_ledger.id
                )
            )
        )
        assert len(first_grant_allocations) == 1
        assert first_grant_allocations[0].delta_units == payload["units"]
        granted_package = db.scalar(select(LessonHourPackage))
        assert first_grant_allocations[0].package_id == granted_package.id
        stored_expiry = granted_package.expires_at
        if stored_expiry.tzinfo is None:
            stored_expiry = stored_expiry.replace(tzinfo=UTC)
        assert stored_expiry == datetime.fromisoformat(payload["expires_at"])

        replay = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages", json=payload
        )
        assert replay.status_code == 201
        assert replay.json()["balance_units"] == 12
        assert replay.json()["replayed"] is True

        second_payload = {
            **payload,
            "title": "补充课时",
            "units": 5,
            "idempotency_key": "order-lesson-hours-002",
        }
        second = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages",
            json=second_payload,
        )
        assert second.status_code == 201
        assert second.json()["balance_units"] == 17
        second_grant_ledger = db.scalar(
            select(LessonHourLedger).where(
                LessonHourLedger.idempotency_key == second_payload["idempotency_key"]
            )
        )
        second_grant_allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == second_grant_ledger.id
            )
        )
        assert second_grant_allocation is not None
        assert second_grant_allocation.delta_units == second_payload["units"]

        replay_after_spend = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages", json=payload
        )
        assert replay_after_spend.status_code == 201
        assert replay_after_spend.json()["balance_units"] == 17
        assert replay_after_spend.json()["replayed"] is True

        conflicting_replay = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages",
            json={**payload, "title": "Different package"},
        )
        assert conflicting_replay.status_code == 409
        assert db.scalar(select(LessonHourAccount)).balance_units == 17
        assert len(list(db.scalars(select(LessonHourPackage)))) == 2
        assert len(list(db.scalars(select(LessonHourLedger)))) == 2
    finally:
        cleanup(engine, db)


def test_teacher_can_read_only_students_in_owned_class(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "hourteacher")
    try:
        student = User(
            username="hourmember",
            display_name="Hour Member",
            password_hash="test-hash",
            role="student",
        )
        outsider = User(
            username="houroutsider",
            display_name="Hour Outsider",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([student, outsider])
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Hour Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        db.commit()

        allowed = client.get(f"/api/v1/students/{student.id}/lesson-hours")
        denied = client.get(f"/api/v1/students/{outsider.id}/lesson-hours")
        assert allowed.status_code == 200
        assert allowed.json()["balance_units"] == 0
        assert denied.status_code == 404
    finally:
        cleanup(engine, db)


def test_student_can_read_own_balance_but_cannot_grant_hours(monkeypatch):
    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, student, client = setup_client("student", "hourself")
    try:
        own = client.get(f"/api/v1/students/{student.id}/lesson-hours")
        assert own.status_code == 200
        assert own.json()["balance_units"] == 0

        grant = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-packages",
            json={
                "title": "Not allowed",
                "units": 4,
                "idempotency_key": "student-cannot-grant",
            },
        )
        assert grant.status_code == 403
    finally:
        cleanup(engine, db)


def test_attended_session_consumes_once_and_absence_does_not(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "sessionteacher")
    try:
        student = User(
            username="sessionstudent",
            display_name="Session Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Session Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add(account)
        db.flush()
        add_package_balance(db, account, teacher, 60)
        db.commit()

        starts = datetime(2027, 1, 5, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "C++ 课堂",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        session_id = created.json()["id"]

        first = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert first.status_code == 200
        assert first.json()["balance_units"] == 30
        assert first.json()["consumed_minutes"] == 30

        replay = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert replay.status_code == 200
        assert replay.json()["replayed"] is True
        assert db.get(LessonHourAccount, account.id).balance_units == 30
        ledger = list(db.scalars(select(LessonHourLedger)))
        assert len(ledger) == 1
        assert ledger[0].delta_units == -30
    finally:
        cleanup(engine, db)


def test_admin_reverses_consumed_attendance_once_with_compensating_ledger(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "hourrefundadmin")
    try:
        student = User(
            username="refundstudent",
            display_name="Refund Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=admin.id, name="Refund Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=90)
        db.add(account)
        db.flush()
        package = add_package_balance(db, account, admin, 90)
        db.commit()

        starts = datetime(2027, 1, 7, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Correction lesson",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        attendance_id = db.scalar(select(LessonAttendance)).id
        consumed = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert consumed.status_code == 200
        assert db.get(LessonHourAccount, account.id).balance_units == 60
        package_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id == package.id
            )
        )
        assert package_balance.remaining_units == 60
        original_consumption = db.scalar(
            select(LessonHourLedger).where(LessonHourLedger.entry_type == "consumption")
        )
        original_allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == original_consumption.id
            )
        )
        assert original_allocation.delta_units == -30

        original_confirmation = db.get(LessonAttendance, attendance_id)
        original_confirmed_by = original_confirmation.confirmed_by
        original_confirmed_at = original_confirmation.confirmed_at
        reversal = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "管理员核实后撤销误记出勤"},
        )
        assert reversal.status_code == 200
        assert reversal.json()["refunded_minutes"] == 30
        assert reversal.json()["balance_units"] == 90
        assert reversal.json()["replayed"] is False

        replay = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "重复请求"},
        )
        assert replay.status_code == 200
        assert replay.json()["replayed"] is True
        assert replay.json()["balance_units"] == 90
        reversal_entry = db.scalar(
            select(LessonHourLedger).where(LessonHourLedger.entry_type == "reversal")
        )
        assert reversal_entry is not None
        assert reversal_entry.reason == "管理员核实后撤销误记出勤"
        assert reversal_entry.idempotency_key == f"attendance-reversal:{attendance_id}"
        reversed_attendance = db.get(LessonAttendance, attendance_id)
        assert reversed_attendance.status == "cancelled"
        assert reversed_attendance.confirmed_by == original_confirmed_by
        assert reversed_attendance.confirmed_at == original_confirmed_at
        assert reversed_attendance.reversed_by == admin.id
        assert reversed_attendance.reversed_at is not None

        student_sessions = client.get(f"/api/v1/students/{student.id}/lesson-sessions")
        assert student_sessions.status_code == 200
        assert student_sessions.json()[0]["consumed"] is False
        assert student_sessions.json()[0]["reversed"] is True
        teacher_sessions = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions")
        assert teacher_sessions.status_code == 200
        assert teacher_sessions.json()[0]["attendance"][0]["consumed"] is False
        assert teacher_sessions.json()[0]["attendance"][0]["reversed"] is True

        entries = list(db.scalars(select(LessonHourLedger).order_by(LessonHourLedger.created_at)))
        assert len(entries) == 2
        assert entries[0].delta_units == -30
        assert entries[1].delta_units == 30
        assert entries[1].entry_type == "reversal"
        assert package_balance.remaining_units == 90
        reversal_allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == entries[1].id
            )
        )
        assert reversal_allocation.delta_units == 30
        assert reversal_allocation.reverses_allocation_id == original_allocation.id
    finally:
        cleanup(engine, db)


def test_reversal_restores_then_expires_original_package_atomically(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "reversalexpiredpackage")
    try:
        student = User(
            username="reversalexpiredstudent",
            display_name="Reversal Expired Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=admin.id, name="Expired Reversal Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=40)
        db.add(account)
        db.flush()
        package = add_package_balance(db, account, admin, 40)
        db.commit()

        starts = datetime(2027, 1, 9, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Expired package reversal",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 25,
            },
        )
        assert created.status_code == 201
        attendance_id = db.scalar(select(LessonAttendance)).id
        consumed = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert consumed.status_code == 200
        assert consumed.json()["balance_units"] == 15

        package = db.get(LessonHourPackage, package.id)
        package.expires_at = datetime.now(UTC) - timedelta(minutes=1)
        db.commit()

        reversed_response = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "原课时包已过期，撤销后应立即核销"},
        )
        assert reversed_response.status_code == 200
        assert reversed_response.json()["refunded_minutes"] == 25
        assert reversed_response.json()["balance_units"] == 0

        entries = list(
            db.scalars(select(LessonHourLedger).where(LessonHourLedger.account_id == account.id))
        )
        by_type = {entry.entry_type: entry for entry in entries}
        assert set(by_type) == {"consumption", "reversal", "expiry"}
        assert by_type["consumption"].delta_units == -25
        assert by_type["reversal"].delta_units == 25
        assert by_type["expiry"].delta_units == -40
        assert by_type["reversal"].balance_after_units == 40
        assert by_type["expiry"].balance_before_units == 40
        assert by_type["expiry"].balance_after_units == 0

        package_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id == package.id
            )
        )
        assert package_balance.remaining_units == 0
        assert db.get(LessonHourAccount, account.id).balance_units == 0
        allocations = list(
            db.scalars(
                select(LessonHourLedgerAllocation)
                .where(LessonHourLedgerAllocation.ledger_id.in_([entries[1].id, entries[2].id]))
                .order_by(LessonHourLedgerAllocation.ledger_id)
            )
        )
        assert len(allocations) == 2
        reversal_allocation = next(item for item in allocations if item.ledger_id == entries[1].id)
        expiry_allocation = next(item for item in allocations if item.ledger_id == entries[2].id)
        assert reversal_allocation.package_id == package.id
        assert reversal_allocation.delta_units == 25
        assert expiry_allocation.package_id == package.id
        assert expiry_allocation.delta_units == -40
        assert expiry_allocation.reverses_allocation_id is None
    finally:
        cleanup(engine, db)


def test_legacy_attendance_reversal_uses_explicit_recovery_package(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "legacyhourrefund")
    try:
        student = User(
            username="legacyrefundstudent",
            display_name="Legacy Refund Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=admin.id, name="Legacy Refund Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add(account)
        db.flush()
        original_package = add_package_balance(db, account, admin, 60)
        db.commit()

        starts = datetime(2027, 1, 8, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Legacy correction lesson",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        attendance_id = db.scalar(select(LessonAttendance)).id
        consumed = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert consumed.status_code == 200
        original_consumption = db.scalar(
            select(LessonHourLedger).where(LessonHourLedger.entry_type == "consumption")
        )
        original_allocations = list(
            db.scalars(
                select(LessonHourLedgerAllocation).where(
                    LessonHourLedgerAllocation.ledger_id == original_consumption.id
                )
            )
        )
        assert len(original_allocations) == 1

        # Model a pre-allocation historical consumption: its source package is unknown.
        for allocation in original_allocations:
            db.delete(allocation)
        db.commit()

        reversal = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "历史课时记录无法追溯原始课时包"},
        )
        assert reversal.status_code == 200
        assert reversal.json()["refunded_minutes"] == 30
        assert reversal.json()["balance_units"] == 60

        recovery_packages = list(
            db.scalars(
                select(LessonHourPackage).where(
                    LessonHourPackage.source_type == "reversal_recovery"
                )
            )
        )
        assert len(recovery_packages) == 1
        recovery = recovery_packages[0]
        assert recovery.title == "Historical attendance reversal recovery"
        assert recovery.account_id == account.id
        assert recovery.total_units == 30
        assert recovery.expires_at is None

        original_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id == original_package.id
            )
        )
        recovery_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id == recovery.id
            )
        )
        assert original_balance.remaining_units == 30
        assert recovery_balance.remaining_units == 30

        reversal_ledger = db.scalar(
            select(LessonHourLedger).where(LessonHourLedger.entry_type == "reversal")
        )
        assert reversal_ledger.package_id == recovery.id
        reversal_allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == reversal_ledger.id
            )
        )
        assert reversal_allocation.package_id == recovery.id
        assert reversal_allocation.delta_units == 30
        assert reversal_allocation.reverses_allocation_id is None
        assert db.get(LessonHourAccount, account.id).balance_units == 60

        replay = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "重复请求不得再次创建恢复包"},
        )
        assert replay.status_code == 200
        assert replay.json()["replayed"] is True
        assert replay.json()["balance_units"] == 60
        assert (
            len(
                list(
                    db.scalars(
                        select(LessonHourPackage).where(
                            LessonHourPackage.source_type == "reversal_recovery"
                        )
                    )
                )
            )
            == 1
        )
        assert (
            len(
                list(
                    db.scalars(
                        select(LessonHourLedger).where(LessonHourLedger.entry_type == "reversal")
                    )
                )
            )
            == 1
        )
    finally:
        cleanup(engine, db)


def test_teacher_cannot_reverse_lesson_attendance(monkeypatch):
    from uuid import uuid4

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _teacher, client = setup_client("teacher", "nohourrefund")
    try:
        response = client.post(
            f"/api/v1/admin/lesson-attendance/{uuid4()}/reverse",
            json={"reason": "teacher cannot issue refunds"},
        )
        assert response.status_code == 403
    finally:
        cleanup(engine, db)


def test_insufficient_balance_does_not_confirm_attendance(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "poorteacher")
    try:
        student = User(
            username="poorstudent",
            display_name="Poor Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Insufficient Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=10)
        db.add(account)
        db.flush()
        add_package_balance(db, account, teacher, 10)
        db.commit()

        starts = datetime(2027, 1, 6, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "算法课",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        session_id = created.json()["id"]
        rejected = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert rejected.status_code == 409
        attendance = db.scalar(select(LessonAttendance))
        assert attendance.status == "pending"
        assert attendance.ledger_id is None
        assert db.scalar(select(LessonHourAccount.balance_units)) == 10
        assert list(db.scalars(select(LessonHourLedger))) == []
    finally:
        cleanup(engine, db)


def test_consumption_allocates_earliest_expiring_packages_first(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "fifoteacher")
    try:
        student = User(
            username="fifostudent",
            display_name="FIFO Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="FIFO Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=50)
        db.add(account)
        db.flush()
        now = datetime.now(UTC)
        later = add_package_balance(db, account, teacher, 20, now + timedelta(days=20))
        earlier = add_package_balance(db, account, teacher, 20, now + timedelta(days=10))
        no_expiry = add_package_balance(db, account, teacher, 10)
        db.commit()

        starts = now + timedelta(days=30)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "FIFO lesson",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        response = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert response.status_code == 200
        balances = {
            package.id: db.scalar(
                select(LessonHourPackageBalance.remaining_units).where(
                    LessonHourPackageBalance.package_id == package.id
                )
            )
            for package in (earlier, later, no_expiry)
        }
        assert balances == {earlier.id: 0, later.id: 10, no_expiry.id: 10}
        allocations = list(
            db.scalars(select(LessonHourLedgerAllocation).order_by(LessonHourLedgerAllocation.id))
        )
        assert {(item.package_id, item.delta_units) for item in allocations} == {
            (earlier.id, -20),
            (later.id, -10),
        }
        assert db.get(LessonHourAccount, account.id).balance_units == 20
    finally:
        cleanup(engine, db)


def test_expired_package_balance_cannot_be_consumed(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "expiredpackageteacher")
    try:
        student = User(
            username="expiredpackagestudent",
            display_name="Expired Package Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Expired Package Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=20)
        db.add(account)
        db.flush()
        now = datetime.now(UTC)
        add_package_balance(db, account, teacher, 20, now - timedelta(seconds=1))
        db.commit()

        starts = now + timedelta(days=1)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Expired package lesson",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 10,
            },
        )
        assert created.status_code == 201
        response = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert response.status_code == 409
        # Expiry is a contractual event and is committed before attendance
        # consumption is attempted, even when the active balance is insufficient.
        assert db.get(LessonHourAccount, account.id).balance_units == 0
        attendance = db.scalar(select(LessonAttendance))
        assert attendance.status == "pending"
        expiry_entries = list(
            db.scalars(select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry"))
        )
        assert len(expiry_entries) == 1
        assert expiry_entries[0].delta_units == -20
        expiry_allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == expiry_entries[0].id
            )
        )
        assert expiry_allocation.delta_units == -20
    finally:
        cleanup(engine, db)


def test_admin_expiry_settlement_is_append_only_and_idempotent(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "expiryadmin")
    try:
        student = User(
            username="expirystudent",
            display_name="Expiry Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        account = LessonHourAccount(student_id=student.id, balance_units=50)
        db.add(account)
        db.flush()
        expired = add_package_balance(
            db, account, admin, 30, datetime.now(UTC) - timedelta(seconds=1)
        )
        active = add_package_balance(db, account, admin, 20, datetime.now(UTC) + timedelta(days=10))
        db.commit()

        first = client.post(f"/api/v1/admin/students/{student.id}/lesson-hour-expiries/settle")
        assert first.status_code == 200
        assert first.json()["settled_minutes"] == 30
        assert first.json()["balance_units"] == 20
        expired_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id == expired.id
            )
        )
        active_balance = db.scalar(
            select(LessonHourPackageBalance).where(LessonHourPackageBalance.package_id == active.id)
        )
        assert expired_balance.remaining_units == 0
        assert active_balance.remaining_units == 20
        expiry_ledger = db.scalar(
            select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry")
        )
        assert expiry_ledger.delta_units == -30
        allocation = db.scalar(
            select(LessonHourLedgerAllocation).where(
                LessonHourLedgerAllocation.ledger_id == expiry_ledger.id
            )
        )
        assert allocation.package_id == expired.id
        assert allocation.delta_units == -30

        replay = client.post(f"/api/v1/admin/students/{student.id}/lesson-hour-expiries/settle")
        assert replay.status_code == 200
        assert replay.json()["settled_minutes"] == 0
        assert replay.json()["balance_units"] == 20
        assert (
            len(
                list(
                    db.scalars(
                        select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry")
                    )
                )
            )
            == 1
        )
    finally:
        cleanup(engine, db)


def test_attendance_settles_expiry_before_consuming_active_packages(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "expiryteacher")
    try:
        student = User(
            username="expiryattendstudent",
            display_name="Expiry Attend Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Expiry Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=50)
        db.add(account)
        db.flush()
        add_package_balance(db, account, teacher, 20, datetime.now(UTC) - timedelta(seconds=1))
        active = add_package_balance(
            db, account, teacher, 30, datetime.now(UTC) + timedelta(days=10)
        )
        db.commit()

        starts = datetime.now(UTC) + timedelta(days=1)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Expiry-aware lesson",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 20,
            },
        )
        assert created.status_code == 201
        response = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert response.status_code == 200
        assert response.json()["balance_units"] == 10
        active_balance = db.scalar(
            select(LessonHourPackageBalance).where(LessonHourPackageBalance.package_id == active.id)
        )
        assert active_balance.remaining_units == 10
        entries = list(
            db.scalars(
                select(LessonHourLedger).order_by(LessonHourLedger.balance_before_units.desc())
            )
        )
        assert [entry.entry_type for entry in entries] == ["expiry", "consumption"]
        assert [entry.delta_units for entry in entries] == [-20, -20]
    finally:
        cleanup(engine, db)


def test_attendance_reversal_rejects_invalid_reason_lengths(monkeypatch):
    from uuid import uuid4

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "invalidreversalreason")
    try:
        attendance_id = uuid4()
        too_short = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "no"},
        )
        too_long = client.post(
            f"/api/v1/admin/lesson-attendance/{attendance_id}/reverse",
            json={"reason": "x" * 501},
        )
        assert too_short.status_code == 422
        assert too_long.status_code == 422
        assert list(db.scalars(select(LessonHourLedger))) == []
    finally:
        cleanup(engine, db)


def test_student_cannot_be_double_booked_across_different_teachers(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "scheduleadmin")
    try:
        teacher_one = User(
            username="scheduleteacherone",
            display_name="Teacher One",
            password_hash="test-hash",
            role="teacher",
        )
        teacher_two = User(
            username="scheduleteachertwo",
            display_name="Teacher Two",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username="doublebookedstudent",
            display_name="Double Booked Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher_one, teacher_two, student])
        db.flush()
        classroom_one = Classroom(teacher_id=teacher_one.id, name="Class One")
        classroom_two = Classroom(teacher_id=teacher_two.id, name="Class Two")
        db.add_all([classroom_one, classroom_two])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(
                    classroom_id=classroom_one.id,
                    student_id=student.id,
                ),
                ClassroomMembership(
                    classroom_id=classroom_two.id,
                    student_id=student.id,
                ),
            ]
        )
        db.commit()

        starts = datetime(2027, 2, 1, 9, 0, tzinfo=UTC)
        first = client.post(
            f"/api/v1/teacher/classrooms/{classroom_one.id}/lesson-sessions",
            json={
                "title": "First class",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert first.status_code == 201
        first_session = db.scalar(
            select(LessonSession).where(LessonSession.classroom_id == classroom_one.id)
        )
        legacy_missing_attendance = db.scalar(
            select(LessonAttendance).where(LessonAttendance.session_id == first_session.id)
        )
        assert legacy_missing_attendance is not None
        # Simulate a legacy scheduled session whose roster snapshot omitted this member.
        db.delete(legacy_missing_attendance)
        db.commit()

        overlapping = client.post(
            f"/api/v1/teacher/classrooms/{classroom_two.id}/lesson-sessions",
            json={
                "title": "Overlapping class",
                "starts_at": (starts + timedelta(minutes=30)).isoformat(),
                "ends_at": (starts + timedelta(minutes=90)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert overlapping.status_code == 409
        assert "student" in overlapping.json()["detail"].lower()

        adjacent = client.post(
            f"/api/v1/teacher/classrooms/{classroom_two.id}/lesson-sessions",
            json={
                "title": "Adjacent class",
                "starts_at": (starts + timedelta(hours=1)).isoformat(),
                "ends_at": (starts + timedelta(hours=2)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert adjacent.status_code == 201
        assert len(list(db.scalars(select(LessonSession)))) == 2
    finally:
        cleanup(engine, db)


def test_archived_class_sessions_do_not_block_new_student_schedule(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, _admin, client = setup_client("admin", "archivedscheduleadmin")
    try:
        teacher_one = User(
            username="archivedscheduleteacherone",
            display_name="Teacher One",
            password_hash="test-hash",
            role="teacher",
        )
        teacher_two = User(
            username="archivedscheduleteachertwo",
            display_name="Teacher Two",
            password_hash="test-hash",
            role="teacher",
        )
        student = User(
            username="archivedschedulestudent",
            display_name="Archived Schedule Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([teacher_one, teacher_two, student])
        db.flush()
        active_class = Classroom(teacher_id=teacher_one.id, name="Active Schedule Class")
        archived_class = Classroom(
            teacher_id=teacher_two.id,
            name="Archived Schedule Class",
            status="archived",
        )
        db.add_all([active_class, archived_class])
        db.flush()
        db.add_all(
            [
                ClassroomMembership(classroom_id=active_class.id, student_id=student.id),
                ClassroomMembership(classroom_id=archived_class.id, student_id=student.id),
            ]
        )
        starts = datetime(2027, 2, 5, 9, 0, tzinfo=UTC)
        db.add(
            LessonSession(
                classroom_id=archived_class.id,
                title="Archived class old schedule",
                starts_at=starts,
                ends_at=starts + timedelta(hours=1),
                unit_cost_minutes=30,
                created_by=teacher_two.id,
            )
        )
        db.commit()

        scheduled = client.post(
            f"/api/v1/teacher/classrooms/{active_class.id}/lesson-sessions",
            json={
                "title": "New active class",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert scheduled.status_code == 201
        assert len(list(db.scalars(select(LessonSession)))) == 2
    finally:
        cleanup(engine, db)


def test_list_lesson_sessions_loads_all_attendance_in_one_query(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "bulklistteacher")
    select_count = 0

    def count_selects(_conn, _cursor, statement, _parameters, _context, _executemany):
        nonlocal select_count
        if statement.lstrip().upper().startswith("SELECT"):
            select_count += 1

    try:
        students = [
            User(
                username="bulkstudentb",
                display_name="Beta",
                password_hash="test-hash",
                role="student",
            ),
            User(
                username="bulkstudenta",
                display_name="Alpha",
                password_hash="test-hash",
                role="student",
            ),
        ]
        db.add_all(students)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Bulk List Class")
        db.add(classroom)
        db.flush()
        starts = datetime(2027, 2, 1, 9, 0, tzinfo=UTC)
        sessions = [
            LessonSession(
                classroom_id=classroom.id,
                title=f"Session {index}",
                starts_at=starts + timedelta(days=index),
                ends_at=starts + timedelta(days=index, hours=1),
                unit_cost_minutes=30,
                created_by=teacher.id,
            )
            for index in range(2)
        ]
        db.add_all(sessions)
        db.flush()
        db.add_all(
            [
                LessonAttendance(session_id=session.id, student_id=student.id, status="pending")
                for session in sessions
                for student in students
            ]
        )
        db.commit()
        db.refresh(teacher)
        db.expire(classroom)

        event.listen(engine, "before_cursor_execute", count_selects)
        response = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions")
        event.remove(engine, "before_cursor_execute", count_selects)

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 2
        assert [row["display_name"] for row in body[0]["attendance"]] == ["Alpha", "Beta"]
        assert [row["display_name"] for row in body[1]["attendance"]] == ["Alpha", "Beta"]
        # One classroom lookup, one session query, and one batched attendance query.
        assert select_count == 3
    finally:
        if event.contains(engine, "before_cursor_execute", count_selects):
            event.remove(engine, "before_cursor_execute", count_selects)
        cleanup(engine, db)


def test_cancel_lesson_session_records_reason_and_cancels_pending_attendance(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "cancelteacher")
    try:
        student = User(
            username="cancelstudent",
            display_name="Cancel Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Cancellation Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        db.commit()

        starts = datetime(2027, 2, 10, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Scheduled class",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        session_id = created.json()["id"]
        attendance = db.scalar(select(LessonAttendance))
        assert attendance.status == "pending"

        cancelled = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "教师临时调整，课程改期"},
        )
        assert cancelled.status_code == 200
        assert cancelled.json()["status"] == "cancelled"
        assert cancelled.json()["replayed"] is False
        db.refresh(attendance)
        session = db.get(LessonSession, UUID(session_id))
        assert session.status == "cancelled"
        assert session.cancellation_reason == "教师临时调整，课程改期"
        assert session.cancelled_by == teacher.id
        assert session.cancelled_at is not None
        assert attendance.status == "cancelled"
        assert attendance.confirmed_by == teacher.id
        assert attendance.confirmed_at is not None
        assert list(db.scalars(select(LessonHourLedger))) == []

        replay = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "重放请求不得覆盖首次取消原因"},
        )
        assert replay.status_code == 200
        assert replay.json()["replayed"] is True
        assert replay.json()["cancellation_reason"] == "教师临时调整，课程改期"
        db.refresh(session)
        assert session.cancellation_reason == "教师临时调整，课程改期"

        teacher_schedule = client.get(f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions")
        assert teacher_schedule.status_code == 200
        assert teacher_schedule.json()[0]["cancellation_reason"] == "教师临时调整，课程改期"
        student_schedule = client.get(f"/api/v1/students/{student.id}/lesson-sessions")
        assert student_schedule.status_code == 200
        assert student_schedule.json()[0]["cancellation_reason"] == "教师临时调整，课程改期"
    finally:
        cleanup(engine, db)


def test_cancel_lesson_session_rejects_unreversed_consumed_attendance(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "cancelconsumed")
    try:
        student = User(
            username="cancelconsumedstudent",
            display_name="Consumed Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        classroom = Classroom(teacher_id=teacher.id, name="Consumed Cancellation Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add(account)
        db.flush()
        add_package_balance(db, account, teacher, 60)
        db.commit()

        starts = datetime(2027, 2, 11, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Already consumed class",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        session_id = created.json()["id"]
        attended = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert attended.status_code == 200
        assert attended.json()["balance_units"] == 30

        rejected = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "需要取消已确认课程"},
        )
        assert rejected.status_code == 409
        session = db.get(LessonSession, UUID(session_id))
        attendance = db.scalar(select(LessonAttendance))
        assert session.status == "scheduled"
        assert session.cancellation_reason is None
        assert attendance.status == "attended"
        assert attendance.ledger_id is not None
        assert attendance.reversal_ledger_id is None
        assert db.get(LessonHourAccount, account.id).balance_units == 30
    finally:
        cleanup(engine, db)


def test_cancel_lesson_session_rejects_short_reason(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, teacher, client = setup_client("teacher", "cancelreason")
    try:
        classroom = Classroom(teacher_id=teacher.id, name="Reason Class")
        db.add(classroom)
        db.commit()
        starts = datetime(2027, 2, 12, 9, 0, tzinfo=UTC)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Reason class",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        rejected = client.post(
            f"/api/v1/teacher/lesson-sessions/{created.json()['id']}/cancel",
            json={"reason": "no"},
        )
        assert rejected.status_code == 422
        session = db.get(LessonSession, UUID(created.json()["id"]))
        assert session.status == "scheduled"
        assert session.cancellation_reason is None
    finally:
        cleanup(engine, db)


def test_legacy_account_requires_admin_attestation_before_consumption(monkeypatch):
    from datetime import UTC, datetime, timedelta

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "legacyreconcileadmin")
    try:
        student = User(
            username="legacyreconstudent",
            display_name="Legacy Reconciliation Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        account = LessonHourAccount(
            student_id=student.id,
            balance_units=60,
            legacy_reconciliation_required=True,
        )
        db.add(account)
        db.flush()
        add_package_balance(db, account, admin, 60)
        classroom = Classroom(teacher_id=admin.id, name="Legacy Reconciliation Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        session = LessonSession(
            classroom_id=classroom.id,
            title="Legacy balance gate",
            starts_at=datetime.now(UTC) + timedelta(days=1),
            ends_at=datetime.now(UTC) + timedelta(days=1, hours=1),
            unit_cost_minutes=30,
            created_by=admin.id,
        )
        db.add(session)
        db.flush()
        attendance = LessonAttendance(
            session_id=session.id, student_id=student.id, status="pending"
        )
        db.add(attendance)
        db.commit()

        balance_response = client.get(f"/api/v1/students/{student.id}/lesson-hours")
        assert balance_response.status_code == 200
        assert balance_response.json()["legacy_reconciliation_required"] is True

        blocked = client.post(
            f"/api/v1/teacher/lesson-sessions/{session.id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert blocked.status_code == 409
        assert "reconciliation" in blocked.json()["detail"].lower()
        assert db.get(LessonHourAccount, account.id).balance_units == 60
        assert (
            db.scalar(select(LessonHourLedger).where(LessonHourLedger.account_id == account.id))
            is None
        )

        mismatch = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-reconciliation",
            json={"verified_balance_units": 59, "reason": "已核对纸质台账和缴费记录"},
        )
        assert mismatch.status_code == 409
        assert db.get(LessonHourAccount, account.id).legacy_reconciliation_required is True

        package_balance = db.scalar(
            select(LessonHourPackageBalance).where(
                LessonHourPackageBalance.package_id
                == db.scalar(
                    select(LessonHourPackage.id).where(LessonHourPackage.account_id == account.id)
                )
            )
        )
        package_balance.remaining_units = 59
        db.commit()
        package_mismatch = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-reconciliation",
            json={"verified_balance_units": 60, "reason": "已核对纸质台账和缴费记录，准备确认"},
        )
        assert package_mismatch.status_code == 409
        assert db.get(LessonHourAccount, account.id).legacy_reconciliation_required is True
        package_balance.remaining_units = 60
        db.commit()

        reconciled = client.post(
            f"/api/v1/admin/students/{student.id}/lesson-hour-reconciliation",
            json={"verified_balance_units": 60, "reason": "已核对纸质台账和缴费记录，确认余额无误"},
        )
        assert reconciled.status_code == 200
        assert reconciled.json()["legacy_reconciliation_required"] is False
        assert reconciled.json()["verified_balance_units"] == 60
        assert reconciled.json()["package_balance_units"] == 60
        assert db.get(LessonHourAccount, account.id).legacy_reconciliation_required is False
        audit = db.scalar(
            select(LessonHourAccountReconciliation).where(
                LessonHourAccountReconciliation.account_id == account.id
            )
        )
        assert audit is not None
        assert audit.actor_id == admin.id
        assert audit.reason == "已核对纸质台账和缴费记录，确认余额无误"

        consumed = client.post(
            f"/api/v1/teacher/lesson-sessions/{session.id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert consumed.status_code == 200
        assert consumed.json()["balance_units"] == 30
    finally:
        cleanup(engine, db)
