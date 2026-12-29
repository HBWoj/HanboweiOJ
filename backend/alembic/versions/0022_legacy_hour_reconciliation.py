"""Require manual reconciliation for synthetic legacy lesson-hour balances.

Revision ID: 0022_legacy_hour_reconciliation
Revises: 0021_lesson_session_cancel
"""

import sqlalchemy as sa

from alembic import op

revision = "0022_legacy_hour_reconciliation"
down_revision = "0021_lesson_session_cancel"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "lesson_hour_accounts",
        sa.Column(
            "legacy_reconciliation_required",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.execute(
        """
        UPDATE lesson_hour_accounts AS account
        SET legacy_reconciliation_required = TRUE
        WHERE EXISTS (
            SELECT 1
            FROM lesson_hour_packages AS package
            WHERE package.account_id = account.id
              AND package.note = '__migration_0018_legacy_opening_balance__'
        )
        """
    )
    op.create_table(
        "lesson_hour_account_reconciliations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("verified_balance_units", sa.Integer(), nullable=False),
        sa.Column("ledger_balance_units", sa.Integer(), nullable=False),
        sa.Column("package_balance_units", sa.Integer(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "verified_balance_units >= 0",
            name="ck_lesson_hour_reconciliation_verified_nonnegative",
        ),
        sa.CheckConstraint(
            "package_balance_units >= 0",
            name="ck_lesson_hour_reconciliation_packages_nonnegative",
        ),
        sa.ForeignKeyConstraint(["account_id"], ["lesson_hour_accounts.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["actor_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_lesson_hour_reconciliations_account_created",
        "lesson_hour_account_reconciliations",
        ["account_id", "created_at"],
    )
    op.execute(
        """
        CREATE FUNCTION reject_lesson_hour_reconciliation_mutation()
        RETURNS trigger AS $reconciliation$
        BEGIN
            RAISE EXCEPTION 'lesson-hour reconciliation records are append-only';
            RETURN NULL;
        END;
        $reconciliation$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_lesson_hour_reconciliation_immutable
        BEFORE UPDATE OR DELETE ON lesson_hour_account_reconciliations
        FOR EACH ROW EXECUTE FUNCTION reject_lesson_hour_reconciliation_mutation()
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_lesson_hour_reconciliation_immutable "
        "ON lesson_hour_account_reconciliations"
    )
    op.drop_index(
        "ix_lesson_hour_reconciliations_account_created",
        table_name="lesson_hour_account_reconciliations",
    )
    op.drop_table("lesson_hour_account_reconciliations")
    op.execute("DROP FUNCTION IF EXISTS reject_lesson_hour_reconciliation_mutation()")
    op.drop_column("lesson_hour_accounts", "legacy_reconciliation_required")
