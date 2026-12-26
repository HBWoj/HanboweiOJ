"""One-shot, externally scheduled lesson-hour expiry settlement worker.

Run this module from a trusted backend deployment (for example, a cron job).
It only appends expiry ledger/allocation rows through the existing domain service;
it never executes student code or exposes an HTTP endpoint.
"""

from __future__ import annotations

import logging
import os
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal, engine
from app.domain_models import (
    LessonHourAccount,
    LessonHourPackage,
    LessonHourPackageBalance,
)
from app.lesson_hour_routes import _settle_expired_packages
from app.models import User

LOGGER = logging.getLogger("hanbowei.lesson_hour_expiry")


def settle_due_accounts(
    session_factory: Callable[[], Session],
    actor_id: UUID,
    *,
    now: datetime | None = None,
) -> dict[str, int]:
    """Settle due packages account-by-account, committing each account atomically.

    A configured active admin user is used as the auditable system actor. The
    account row is locked with SKIP LOCKED so concurrent worker instances do not
    wait on an account already being settled by another worker or attendance flow.
    """
    settled_at = now or datetime.now(UTC)
    if settled_at.tzinfo is None:
        raise ValueError("Settlement timestamp must be timezone-aware")

    discovery = session_factory()
    try:
        actor = discovery.get(User, actor_id)
        if actor is None or actor.role != "admin" or not actor.is_active:
            raise RuntimeError("Configured expiry worker actor must be an active admin")
        candidate_ids = list(
            discovery.scalars(
                select(LessonHourAccount.id)
                .join(
                    LessonHourPackage,
                    LessonHourPackage.account_id == LessonHourAccount.id,
                )
                .join(
                    LessonHourPackageBalance,
                    LessonHourPackageBalance.package_id == LessonHourPackage.id,
                )
                .where(
                    LessonHourPackage.expires_at.is_not(None),
                    LessonHourPackage.expires_at <= settled_at,
                    LessonHourPackageBalance.remaining_units > 0,
                )
                .distinct()
                .order_by(LessonHourAccount.id)
            )
        )
    finally:
        discovery.close()

    accounts_processed = 0
    minutes_settled = 0
    failures = 0
    for account_id in candidate_ids:
        db = session_factory()
        try:
            account = db.scalar(
                select(LessonHourAccount)
                .where(LessonHourAccount.id == account_id)
                .with_for_update(skip_locked=True)
            )
            if account is None:
                db.rollback()
                continue
            # Re-checks all package balances under the account lock. The service
            # is idempotent because settled packages have zero remaining balance.
            settled = _settle_expired_packages(db, account, actor, settled_at)
            if settled:
                db.commit()
                accounts_processed += 1
                minutes_settled += settled
            else:
                db.rollback()
        except Exception as exc:  # noqa: BLE001 - process other accounts safely.
            db.rollback()
            failures += 1
            LOGGER.error(
                "Lesson-hour expiry account settlement failed: account_id=%s error_type=%s",
                account_id,
                type(exc).__name__,
            )
        finally:
            db.close()

    return {
        "candidate_accounts": len(candidate_ids),
        "accounts_processed": accounts_processed,
        "minutes_settled": minutes_settled,
        "failures": failures,
    }


def main() -> int:
    if engine.dialect.name != "postgresql":
        raise RuntimeError("Lesson-hour expiry worker requires PostgreSQL row-lock semantics")

    raw_actor_id = os.environ.get("LESSON_HOUR_EXPIRY_ACTOR_ID", "").strip()
    if not raw_actor_id:
        raise RuntimeError("LESSON_HOUR_EXPIRY_ACTOR_ID is required")
    try:
        actor_id = UUID(raw_actor_id)
    except ValueError as exc:
        raise RuntimeError("LESSON_HOUR_EXPIRY_ACTOR_ID must be a UUID") from exc

    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO").upper())
    summary = settle_due_accounts(SessionLocal, actor_id)
    LOGGER.info(
        "Lesson-hour expiry run finished: candidates=%d processed=%d minutes=%d failures=%d",
        summary["candidate_accounts"],
        summary["accounts_processed"],
        summary["minutes_settled"],
        summary["failures"],
    )
    return 1 if summary["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
