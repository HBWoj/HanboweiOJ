"""Backfill exact package allocations for historical grant ledger entries.

Revision ID: 0019_backfill_lesson_hour_grants
Revises: 0018_lesson_pkg_alloc
"""

import sqlalchemy as sa

from alembic import op

revision = "0019_backfill_lesson_hour_grants"
down_revision = "0018_lesson_pkg_alloc"
branch_labels = None
depends_on = None


def upgrade() -> None:
    connection = op.get_bind()
    invalid_grants = connection.execute(
        sa.text(
            """
            SELECT count(*)
            FROM lesson_hour_ledger AS ledger
            LEFT JOIN lesson_hour_packages AS package
              ON package.id = ledger.package_id
            WHERE ledger.entry_type IN ('purchase_record', 'gift', 'adjustment')
              AND ledger.delta_units > 0
              AND (
                ledger.package_id IS NULL
                OR package.account_id IS DISTINCT FROM ledger.account_id
              )
            """
        )
    ).scalar_one()
    if invalid_grants:
        raise RuntimeError(
            "Cannot backfill lesson-hour grants: positive grant ledger rows "
            "have missing or cross-account package references."
        )

    connection.execute(
        sa.text(
            """
            INSERT INTO lesson_hour_ledger_allocations (
                id,
                ledger_id,
                package_id,
                delta_units,
                reverses_allocation_id,
                created_at
            )
            SELECT
                gen_random_uuid(),
                ledger.id,
                ledger.package_id,
                ledger.delta_units,
                NULL,
                ledger.created_at
            FROM lesson_hour_ledger AS ledger
            WHERE ledger.entry_type IN ('purchase_record', 'gift', 'adjustment')
              AND ledger.delta_units > 0
              AND NOT EXISTS (
                SELECT 1
                FROM lesson_hour_ledger_allocations AS allocation
                WHERE allocation.ledger_id = ledger.id
              )
            """
        )
    )


def downgrade() -> None:
    # This is an additive data repair. Keep the verified historical attribution
    # rather than deleting immutable allocation rows during a version rollback.
    pass
