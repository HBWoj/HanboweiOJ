from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import engine
from app.domain_models import (
    LessonHourAccount,
    LessonHourLedger,
    LessonHourLedgerAllocation,
    LessonHourPackage,
    LessonHourPackageBalance,
)
from app.models import User

pytestmark = pytest.mark.skipif(
    engine.dialect.name != "postgresql",
    reason="PostgreSQL deferred constraint triggers are required",
)


def _new_account(session: Session) -> tuple[User, LessonHourAccount]:
    token = uuid4().hex
    student = User(
        username=token,
        display_name=f"allocation-test-{token}",
        password_hash="test-only-hash",
        role="student",
    )
    session.add(student)
    session.flush()
    account = LessonHourAccount(student_id=student.id, balance_units=0)
    session.add(account)
    session.flush()
    return student, account


def _new_package(
    session: Session, account: LessonHourAccount, actor: User, units: int
) -> LessonHourPackage:
    package = LessonHourPackage(
        account_id=account.id,
        title="Allocation guard test",
        total_units=units,
        source_type="gift",
        note="ephemeral database constraint test",
        created_by=actor.id,
    )
    session.add(package)
    session.flush()
    return package


def _new_ledger(
    session: Session,
    account: LessonHourAccount,
    actor: User,
    *,
    delta: int,
    package_id=None,
) -> LessonHourLedger:
    before = max(0, -delta)
    ledger = LessonHourLedger(
        account_id=account.id,
        package_id=package_id,
        delta_units=delta,
        balance_before_units=before,
        balance_after_units=before + delta,
        entry_type="gift" if delta > 0 else "consumption",
        reason="PostgreSQL allocation guard test",
        idempotency_key=f"allocation-guard:{uuid4().hex}",
        actor_id=actor.id,
    )
    session.add(ledger)
    session.flush()
    return ledger


def _force_deferred_constraints(session: Session) -> None:
    session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))


def test_postgres_accepts_multi_package_allocation_with_exact_total():
    with Session(engine) as session:
        try:
            actor, account = _new_account(session)
            first = _new_package(session, account, actor, 4)
            second = _new_package(session, account, actor, 6)
            ledger = _new_ledger(session, account, actor, delta=-10)
            session.add_all(
                [
                    LessonHourLedgerAllocation(
                        ledger_id=ledger.id, package_id=first.id, delta_units=-4
                    ),
                    LessonHourLedgerAllocation(
                        ledger_id=ledger.id, package_id=second.id, delta_units=-6
                    ),
                ]
            )
            session.flush()
            _force_deferred_constraints(session)
        finally:
            session.rollback()


def test_postgres_rejects_ledger_without_package_allocations():
    with Session(engine) as session:
        try:
            actor, account = _new_account(session)
            package = _new_package(session, account, actor, 10)
            _new_ledger(session, account, actor, delta=10, package_id=package.id)
            session.flush()
            with pytest.raises(IntegrityError):
                _force_deferred_constraints(session)
        finally:
            session.rollback()


def test_postgres_rejects_allocation_total_that_differs_from_ledger():
    with Session(engine) as session:
        try:
            actor, account = _new_account(session)
            package = _new_package(session, account, actor, 10)
            ledger = _new_ledger(session, account, actor, delta=10, package_id=package.id)
            session.add(
                LessonHourLedgerAllocation(
                    ledger_id=ledger.id, package_id=package.id, delta_units=9
                )
            )
            session.flush()
            with pytest.raises(IntegrityError):
                _force_deferred_constraints(session)
        finally:
            session.rollback()


def test_postgres_rejects_cross_account_package_allocation():
    with Session(engine) as session:
        try:
            actor, account = _new_account(session)
            other_actor, other_account = _new_account(session)
            foreign_package = _new_package(session, other_account, other_actor, 10)
            ledger = _new_ledger(session, account, actor, delta=10)
            session.add(
                LessonHourLedgerAllocation(
                    ledger_id=ledger.id,
                    package_id=foreign_package.id,
                    delta_units=10,
                )
            )
            session.flush()
            with pytest.raises(IntegrityError):
                _force_deferred_constraints(session)
        finally:
            session.rollback()


def test_postgres_account_row_lock_serializes_competing_consumption():
    """Two concurrent spends cannot both consume a balance that covers only one."""
    with Session(engine) as setup:
        actor, account = _new_account(setup)
        account.balance_units = 10
        student_id = account.student_id
        actor_id = actor.id
        setup.commit()

    start = Barrier(2)

    def attempt_consumption() -> bool:
        with Session(engine) as session:
            start.wait(timeout=10)
            locked_account = session.scalar(
                select(LessonHourAccount)
                .where(LessonHourAccount.student_id == student_id)
                .with_for_update()
            )
            assert locked_account is not None
            if locked_account.balance_units < 7:
                session.rollback()
                return False
            locked_account.balance_units -= 7
            session.commit()
            return True

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _index: attempt_consumption(), range(2)))
        assert sorted(results) == [False, True]
        with Session(engine) as verify:
            remaining = verify.scalar(
                select(LessonHourAccount.balance_units).where(
                    LessonHourAccount.student_id == student_id
                )
            )
            assert remaining == 3
    finally:
        with Session(engine) as cleanup_session:
            cleanup_session.query(LessonHourAccount).filter_by(
                student_id=student_id
            ).delete()
            cleanup_session.query(User).filter_by(id=actor_id).delete()
            cleanup_session.commit()


def test_postgres_rejected_ledger_rolls_back_account_and_package_balance_changes():
    """A deferred allocation-guard failure must not leave partial balance mutations."""
    with Session(engine) as session:
        actor, account = _new_account(session)
        account.balance_units = 10
        package = _new_package(session, account, actor, 10)
        package_balance = LessonHourPackageBalance(
            package_id=package.id,
            remaining_units=10,
        )
        session.add(package_balance)
        session.commit()
        student_id = account.student_id
        actor_id = actor.id
        package_id = package.id
        ledger_key = f"rollback-atomicity:{uuid4().hex}"

        try:
            ledger = _new_ledger(
                session,
                account,
                actor,
                delta=-7,
                package_id=package.id,
            )
            ledger.idempotency_key = ledger_key
            account.balance_units = 3
            package_balance.remaining_units = 3
            session.flush()
            with pytest.raises(IntegrityError):
                _force_deferred_constraints(session)
        finally:
            session.rollback()

    with Session(engine) as verify:
        assert verify.scalar(
            select(LessonHourAccount.balance_units).where(
                LessonHourAccount.student_id == student_id
            )
        ) == 10
        assert verify.scalar(
            select(LessonHourPackageBalance.remaining_units).where(
                LessonHourPackageBalance.package_id == package_id
            )
        ) == 10
        assert verify.query(LessonHourLedger).filter_by(
            idempotency_key=ledger_key
        ).count() == 0
        verify.query(LessonHourPackageBalance).filter_by(
            package_id=package_id
        ).delete()
        verify.query(LessonHourPackage).filter_by(id=package_id).delete()
        verify.query(LessonHourAccount).filter_by(
            student_id=student_id
        ).delete()
        verify.query(User).filter_by(id=actor_id).delete()
        verify.commit()
