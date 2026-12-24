"""Create student lesson-hour accounts, packages and append-only ledger.

Revision ID: 0015_lesson_hour_ledger
Revises: 0014_contest_scoring_version
"""

import sqlalchemy as sa

from alembic import op

revision = "0015_lesson_hour_ledger"
down_revision = "0014_contest_scoring_version"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lesson_hour_accounts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("balance_units", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "balance_units >= 0", name="ck_lesson_hour_accounts_balance_nonnegative"
        ),
        sa.ForeignKeyConstraint(["student_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", name="uq_lesson_hour_accounts_student"),
    )
    op.create_table(
        "lesson_hour_packages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("total_units", sa.Integer(), nullable=False),
        sa.Column("source_type", sa.String(24), nullable=False),
        sa.Column("note", sa.Text(), nullable=False, server_default=""),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("total_units > 0", name="ck_lesson_hour_packages_units_positive"),
        sa.CheckConstraint(
            "length(source_type) BETWEEN 1 AND 24", name="ck_lesson_hour_packages_source"
        ),
        sa.ForeignKeyConstraint(["account_id"], ["lesson_hour_accounts.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_lesson_hour_packages_account_created",
        "lesson_hour_packages",
        ["account_id", "created_at"],
    )
    op.create_table(
        "lesson_hour_ledger",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("account_id", sa.Uuid(), nullable=False),
        sa.Column("package_id", sa.Uuid(), nullable=True),
        sa.Column("delta_units", sa.Integer(), nullable=False),
        sa.Column("balance_before_units", sa.Integer(), nullable=False),
        sa.Column("balance_after_units", sa.Integer(), nullable=False),
        sa.Column("entry_type", sa.String(24), nullable=False),
        sa.Column("reason", sa.String(500), nullable=False),
        sa.Column("idempotency_key", sa.String(100), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("delta_units != 0", name="ck_lesson_hour_ledger_delta_nonzero"),
        sa.CheckConstraint(
            "balance_before_units >= 0", name="ck_lesson_hour_ledger_before_nonnegative"
        ),
        sa.CheckConstraint(
            "balance_after_units >= 0", name="ck_lesson_hour_ledger_after_nonnegative"
        ),
        sa.CheckConstraint(
            "balance_after_units = balance_before_units + delta_units",
            name="ck_lesson_hour_ledger_balance_math",
        ),
        sa.ForeignKeyConstraint(["account_id"], ["lesson_hour_accounts.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["package_id"], ["lesson_hour_packages.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["actor_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_lesson_hour_ledger_idempotency"),
    )
    op.create_index(
        "ix_lesson_hour_ledger_account_created",
        "lesson_hour_ledger",
        ["account_id", "created_at"],
    )
    op.execute(
        """
        CREATE FUNCTION reject_lesson_hour_ledger_mutation()
        RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'lesson hour ledger is append-only';
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_lesson_hour_ledger_immutable
        BEFORE UPDATE OR DELETE ON lesson_hour_ledger
        FOR EACH ROW EXECUTE FUNCTION reject_lesson_hour_ledger_mutation()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_lesson_hour_ledger_immutable ON lesson_hour_ledger")
    op.execute("DROP FUNCTION IF EXISTS reject_lesson_hour_ledger_mutation()")
    op.drop_index("ix_lesson_hour_ledger_account_created", table_name="lesson_hour_ledger")
    op.drop_table("lesson_hour_ledger")
    op.drop_index("ix_lesson_hour_packages_account_created", table_name="lesson_hour_packages")
    op.drop_table("lesson_hour_packages")
    op.drop_table("lesson_hour_accounts")
