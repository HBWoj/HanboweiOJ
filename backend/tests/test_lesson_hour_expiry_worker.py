from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, engine as application_engine
from app.domain_models import (
    LessonHourAccount,
    LessonHourLedger,
    LessonHourLedgerAllocation,
    LessonHourPackage,
    LessonHourPackageBalance,
)
from app.lesson_hour_expiry_worker import settle_due_accounts
from app.models import User


def test_expiry_worker_settles_due_packages_once_per_account():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(
        bind=engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )
    now = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)
    actor_id = uuid4()
    try:
        with session_factory() as db:
            actor = User(
                id=actor_id,
                username="expiry_worker_admin",
                display_name="Expiry Worker",
                password_hash="test-hash",
                role="admin",
            )
            student = User(
                username="expiry_worker_student",
                display_name="Expiry Student",
                password_hash="test-hash",
                role="student",
            )
            db.add_all([actor, student])
            db.flush()
            account = LessonHourAccount(student_id=student.id, balance_units=45)
            db.add(account)
            db.flush()

            expired = LessonHourPackage(
                account_id=account.id,
                title="Expired package",
                total_units=25,
                source_type="gift",
                note="test",
                expires_at=now - timedelta(seconds=1),
                created_by=actor.id,
            )
            active = LessonHourPackage(
                account_id=account.id,
                title="Active package",
                total_units=20,
                source_type="gift",
                note="test",
                expires_at=now + timedelta(days=1),
                created_by=actor.id,
            )
            db.add_all([expired, active])
            db.flush()
            db.add_all(
                [
                    LessonHourPackageBalance(package_id=expired.id, remaining_units=25),
                    LessonHourPackageBalance(package_id=active.id, remaining_units=20),
                ]
            )
            db.commit()
            expired_id = expired.id
            active_id = active.id
            account_id = account.id

        first = settle_due_accounts(session_factory, actor_id, now=now)
        assert first == {
            "candidate_accounts": 1,
            "accounts_processed": 1,
            "minutes_settled": 25,
            "failures": 0,
        }

        with session_factory() as db:
            account = db.get(LessonHourAccount, account_id)
            expired_balance = db.scalar(
                select(LessonHourPackageBalance).where(
                    LessonHourPackageBalance.package_id == expired_id
                )
            )
            active_balance = db.scalar(
                select(LessonHourPackageBalance).where(
                    LessonHourPackageBalance.package_id == active_id
                )
            )
            expiry_ledgers = list(
                db.scalars(select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry"))
            )
            assert account.balance_units == 20
            assert expired_balance.remaining_units == 0
            assert active_balance.remaining_units == 20
            assert len(expiry_ledgers) == 1
            assert expiry_ledgers[0].delta_units == -25
            allocation = db.scalar(
                select(LessonHourLedgerAllocation).where(
                    LessonHourLedgerAllocation.ledger_id == expiry_ledgers[0].id
                )
            )
            assert allocation.package_id == expired_id
            assert allocation.delta_units == -25

        replay = settle_due_accounts(session_factory, actor_id, now=now)
        assert replay == {
            "candidate_accounts": 0,
            "accounts_processed": 0,
            "minutes_settled": 0,
            "failures": 0,
        }
        with session_factory() as db:
            assert len(
                list(
                    db.scalars(
                        select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry")
                    )
                )
            ) == 1
    finally:
        engine.dispose()


def test_expiry_worker_requires_active_admin_actor():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, class_=Session)
    try:
        with session_factory() as db:
            student = User(
                username="not_expiry_worker_admin",
                display_name="Student",
                password_hash="test-hash",
                role="student",
            )
            db.add(student)
            db.commit()
            student_id = student.id

        try:
            settle_due_accounts(session_factory, student_id)
        except RuntimeError as exc:
            assert "active admin" in str(exc)
        else:
            raise AssertionError("worker accepted a non-admin actor")
    finally:
        engine.dispose()


def test_expiry_worker_rolls_back_failed_account_and_continues(monkeypatch, caplog):
    from app import lesson_hour_expiry_worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(
        bind=engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )
    now = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)
    actor_id = uuid4()
    try:
        with session_factory() as db:
            actor = User(
                id=actor_id,
                username="expiry_worker_isolation_admin",
                display_name="Expiry Worker",
                password_hash="test-hash",
                role="admin",
            )
            db.add(actor)
            db.flush()
            accounts = []
            for index in range(2):
                student = User(
                    username=f"expiry_worker_isolation_student_{index}",
                    display_name=f"Student {index}",
                    password_hash="test-hash",
                    role="student",
                )
                db.add(student)
                db.flush()
                account = LessonHourAccount(student_id=student.id, balance_units=10)
                db.add(account)
                db.flush()
                package = LessonHourPackage(
                    account_id=account.id,
                    title=f"Expired {index}",
                    total_units=10,
                    source_type="gift",
                    note="test",
                    expires_at=now - timedelta(seconds=1),
                    created_by=actor.id,
                )
                db.add(package)
                db.flush()
                db.add(LessonHourPackageBalance(package_id=package.id, remaining_units=10))
                accounts.append(account)
            db.commit()
            failed_account_id = accounts[0].id
            successful_account_id = accounts[1].id

        original_settle = lesson_hour_expiry_worker._settle_expired_packages

        def fail_one_account(db, account, actor, settled_at):
            if account.id == failed_account_id:
                raise RuntimeError("simulated account-specific failure")
            return original_settle(db, account, actor, settled_at)

        monkeypatch.setattr(
            lesson_hour_expiry_worker,
            "_settle_expired_packages",
            fail_one_account,
        )
        summary = settle_due_accounts(session_factory, actor_id, now=now)
        assert f"account_id={failed_account_id}" in caplog.text
        assert "error_type=RuntimeError" in caplog.text
        assert "simulated account-specific failure" not in caplog.text
        assert summary == {
            "candidate_accounts": 2,
            "accounts_processed": 1,
            "minutes_settled": 10,
            "failures": 1,
        }

        with session_factory() as db:
            failed_account = db.get(LessonHourAccount, failed_account_id)
            successful_account = db.get(LessonHourAccount, successful_account_id)
            assert failed_account.balance_units == 10
            assert successful_account.balance_units == 0
            expiry_ledgers = list(
                db.scalars(select(LessonHourLedger).where(LessonHourLedger.entry_type == "expiry"))
            )
            assert len(expiry_ledgers) == 1
            assert expiry_ledgers[0].account_id == successful_account_id
    finally:
        engine.dispose()


def test_postgres_expiry_worker_skips_locked_account_and_retries_later():
    import pytest
    from sqlalchemy import text

    if application_engine.dialect.name != "postgresql":
        pytest.skip("PostgreSQL row-lock semantics are required")

    now = datetime(2026, 12, 26, 12, 0, tzinfo=UTC)
    actor_id = uuid4()
    account_id = None
    package_id = None
    with Session(application_engine) as db:
        actor = User(
            id=actor_id,
            username=f"expiry_lock_admin_{actor_id.hex}",
            display_name="Expiry Lock Admin",
            password_hash="test-hash",
            role="admin",
        )
        student = User(
            username=f"expiry_lock_student_{actor_id.hex}",
            display_name="Expiry Lock Student",
            password_hash="test-hash",
            role="student",
        )
        db.add_all([actor, student])
        db.flush()
        account = LessonHourAccount(student_id=student.id, balance_units=12)
        db.add(account)
        db.flush()
        package = LessonHourPackage(
            account_id=account.id,
            title="Locked expiry package",
            total_units=12,
            source_type="gift",
            note="PostgreSQL worker lock test",
            expires_at=now - timedelta(seconds=1),
            created_by=actor.id,
        )
        db.add(package)
        db.flush()
        db.add(LessonHourPackageBalance(package_id=package.id, remaining_units=12))
        db.commit()
        account_id = account.id
        package_id = package.id

    factory = sessionmaker(
        bind=application_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )
    locker = Session(application_engine)
    try:
        locker.scalar(
            select(LessonHourAccount.id)
            .where(LessonHourAccount.id == account_id)
            .with_for_update()
        )
        skipped = settle_due_accounts(factory, actor_id, now=now)
        assert skipped == {
            "candidate_accounts": 1,
            "accounts_processed": 0,
            "minutes_settled": 0,
            "failures": 0,
        }

        locker.rollback()
        retried = settle_due_accounts(factory, actor_id, now=now)
        assert retried == {
            "candidate_accounts": 1,
            "accounts_processed": 1,
            "minutes_settled": 12,
            "failures": 0,
        }
    finally:
        locker.rollback()
        locker.close()
        with Session(application_engine) as db:
            package_balance = db.scalar(
                select(LessonHourPackageBalance).where(
                    LessonHourPackageBalance.package_id == package_id
                )
            )
            if package_balance is not None:
                db.delete(package_balance)
            ledgers = list(
                db.scalars(
                    select(LessonHourLedger).where(LessonHourLedger.account_id == account_id)
                )
            )
            ledger_ids = [item.id for item in ledgers]
            if ledger_ids:
                db.execute(
                    delete(LessonHourLedgerAllocation).where(
                        LessonHourLedgerAllocation.ledger_id.in_(ledger_ids)
                    )
                )
                for item in ledgers:
                    db.delete(item)
            package = db.get(LessonHourPackage, package_id)
            if package is not None:
                db.delete(package)
            account = db.get(LessonHourAccount, account_id)
            student_id = account.student_id if account else None
            if account is not None:
                db.delete(account)
            if student_id is not None:
                db.delete(db.get(User, student_id))
            db.delete(db.get(User, actor_id))
            db.commit()
