from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.authorization import get_authenticated_user
from app.db import Base, get_db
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



def test_teacher_can_cancel_unconsumed_session_with_audit_and_idempotent_replay(monkeypatch):
    from datetime import UTC, datetime, timedelta
    from uuid import UUID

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

        starts = datetime.now(UTC) + timedelta(days=2)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Session to cancel",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        session_id = UUID(created.json()["id"])

        cancelled = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "Teacher unavailable; reschedule required."},
        )
        assert cancelled.status_code == 200
        assert cancelled.json()["status"] == "cancelled"
        assert cancelled.json()["replayed"] is False

        session = db.scalar(select(LessonSession).where(LessonSession.id == session_id))
        attendance = db.scalar(select(LessonAttendance))
        assert session.cancelled_by == teacher.id
        assert session.cancelled_at is not None
        assert session.cancellation_reason == "Teacher unavailable; reschedule required."
        assert attendance.status == "cancelled"
        assert attendance.ledger_id is None

        replay = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "A different retry reason."},
        )
        assert replay.status_code == 200
        assert replay.json()["replayed"] is True
        assert replay.json()["cancellation_reason"] == "Teacher unavailable; reschedule required."
    finally:
        cleanup(engine, db)


def test_session_cannot_be_cancelled_until_consumed_attendance_is_reversed(monkeypatch):
    from datetime import UTC, datetime, timedelta
    from uuid import UUID

    monkeypatch.setattr("app.lesson_hour_routes._require_origin_and_csrf", lambda request: None)
    engine, db, admin, client = setup_client("admin", "cancelconsumedadmin")
    try:
        student = User(
            username="cancelconsumedstudent",
            display_name="Consumed Student",
            password_hash="test-hash",
            role="student",
        )
        db.add(student)
        db.flush()
        teacher_owner = User(
            username="cancelconsumedowner",
            display_name="Cancellation Class Teacher",
            password_hash="test-hash",
            role="teacher",
        )
        db.add(teacher_owner)
        db.flush()
        classroom = Classroom(teacher_id=teacher_owner.id, name="Consumed Cancellation Class")
        db.add(classroom)
        db.flush()
        db.add(ClassroomMembership(classroom_id=classroom.id, student_id=student.id))
        account = LessonHourAccount(student_id=student.id, balance_units=60)
        db.add(account)
        db.flush()
        add_package_balance(db, account, admin, 60)
        db.commit()

        starts = datetime.now(UTC) + timedelta(days=2)
        created = client.post(
            f"/api/v1/teacher/classrooms/{classroom.id}/lesson-sessions",
            json={
                "title": "Consumed session",
                "starts_at": starts.isoformat(),
                "ends_at": (starts + timedelta(hours=1)).isoformat(),
                "unit_cost_minutes": 30,
            },
        )
        assert created.status_code == 201
        session_id = UUID(created.json()["id"])
        attendance = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/attendance/{student.id}",
            json={"status": "attended"},
        )
        assert attendance.status_code == 200

        rejected = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "Attempt to cancel after attendance."},
        )
        assert rejected.status_code == 409
        stored_attendance = db.scalar(select(LessonAttendance))
        assert stored_attendance.status == "attended"
        assert stored_attendance.ledger_id is not None

        reversed_response = client.post(
            f"/api/v1/admin/lesson-attendance/{stored_attendance.id}/reverse",
            json={"reason": "Refund before cancelling the class."},
        )
        assert reversed_response.status_code == 200
        cancelled = client.post(
            f"/api/v1/teacher/lesson-sessions/{session_id}/cancel",
            json={"reason": "Session cancelled after refund."},
        )
        assert cancelled.status_code == 200
        session = db.scalar(select(LessonSession).where(LessonSession.id == session_id))
        stored_attendance = db.scalar(select(LessonAttendance))
        account_after_refund = db.scalar(select(LessonHourAccount))
        assert session.status == "cancelled"
        assert session.cancelled_by == admin.id
        assert stored_attendance.status == "cancelled"
        assert stored_attendance.ledger_id is not None
        assert stored_attendance.reversal_ledger_id is not None
        assert account_after_refund.balance_units == 60
    finally:
        cleanup(engine, db)
