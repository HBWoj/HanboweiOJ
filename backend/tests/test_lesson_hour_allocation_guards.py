from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import engine
from app.domain_models import (
    LessonHourAccount,
    LessonHourAccountReconciliation,
    LessonHourLedger,
    LessonHourLedgerAllocation,
    LessonHourPackage,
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


def test_postgres_rejects_mutation_of_legacy_reconciliation_audit():
    with Session(engine) as session:
        try:
            actor, account = _new_account(session)
            audit = LessonHourAccountReconciliation(
                account_id=account.id,
                verified_balance_units=0,
                ledger_balance_units=0,
                package_balance_units=0,
                reason="Verified against original school records.",
                actor_id=actor.id,
            )
            session.add(audit)
            session.commit()
            audit.reason = "tampered"
            with pytest.raises(IntegrityError):
                session.commit()
        finally:
            session.rollback()
