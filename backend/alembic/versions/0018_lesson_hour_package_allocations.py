"""Introduce package-level balances and immutable ledger allocations.

Revision ID: 0018_lesson_hour_package_allocations
Revises: 0017_lesson_attendance_reversals
"""

import sqlalchemy as sa

from alembic import op

revision = "0018_lesson_hour_package_allocations"
down_revision = "0017_lesson_attendance_reversals"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lesson_hour_package_balances",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("package_id", sa.Uuid(), nullable=False),
        sa.Column("remaining_units", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "remaining_units >= 0", name="ck_lesson_hour_package_balances_nonnegative"
        ),
        sa.ForeignKeyConstraint(
            ["package_id"], ["lesson_hour_packages.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("package_id"),
    )
    op.create_table(
        "lesson_hour_ledger_allocations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ledger_id", sa.Uuid(), nullable=False),
        sa.Column("package_id", sa.Uuid(), nullable=False),
        sa.Column("delta_units", sa.Integer(), nullable=False),
        sa.Column("reverses_allocation_id", sa.Uuid(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "delta_units != 0", name="ck_lesson_hour_allocations_delta_nonzero"
        ),
        sa.ForeignKeyConstraint(["ledger_id"], ["lesson_hour_ledger.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["package_id"], ["lesson_hour_packages.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["reverses_allocation_id"],
            ["lesson_hour_ledger_allocations.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "ledger_id", "package_id", name="uq_lesson_hour_allocation_ledger_package"
        ),
        sa.UniqueConstraint(
            "reverses_allocation_id", name="uq_lesson_hour_allocation_reversal"
        ),
    )
    op.create_index(
        "ix_lesson_hour_allocations_package",
        "lesson_hour_ledger_allocations",
        ["package_id", "created_at"],
    )

    # Historical consumption rows have no package attribution. Preserve them unchanged and
    # migrate only each account's verified current aggregate balance into a synthetic,
    # non-expiring opening package. Existing historical packages receive zero remaining
    # balance so they cannot be counted twice or guessed into FIFO.
    op.execute(
        """
        INSERT INTO lesson_hour_packages
            (id, account_id, title, total_units, source_type, note, expires_at, created_by, created_at)
        SELECT
            gen_random_uuid(),
            account.id,
            'Legacy opening balance',
            account.balance_units,
            'legacy_opening_balance',
            '__migration_0018_legacy_opening_balance__',
            NULL,
            account.student_id,
            now()
        FROM lesson_hour_accounts AS account
        WHERE account.balance_units > 0
        """
    )
    op.execute(
        """
        INSERT INTO lesson_hour_package_balances (id, package_id, remaining_units, created_at)
        SELECT
            gen_random_uuid(),
            package.id,
            CASE
                WHEN package.note = '__migration_0018_legacy_opening_balance__'
                THEN package.total_units
                ELSE 0
            END,
            now()
        FROM lesson_hour_packages AS package
        """
    )
    op.execute(
        """
        CREATE FUNCTION reject_lesson_hour_allocation_mutation()
        RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'lesson hour allocations are append-only';
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_lesson_hour_allocation_immutable
        BEFORE UPDATE OR DELETE ON lesson_hour_ledger_allocations
        FOR EACH ROW EXECUTE FUNCTION reject_lesson_hour_allocation_mutation()
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_lesson_hour_allocation_immutable "
        "ON lesson_hour_ledger_allocations"
    )
    op.execute("DROP FUNCTION IF EXISTS reject_lesson_hour_allocation_mutation()")
    op.drop_index(
        "ix_lesson_hour_allocations_package", table_name="lesson_hour_ledger_allocations"
    )
    op.drop_table("lesson_hour_ledger_allocations")
    op.drop_table("lesson_hour_package_balances")
    op.execute(
        "DELETE FROM lesson_hour_packages "
        "WHERE note = '__migration_0018_legacy_opening_balance__'"
    )
