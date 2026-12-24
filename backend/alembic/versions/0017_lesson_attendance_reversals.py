"""Track compensating reversals for consumed lesson attendance.

Revision ID: 0017_lesson_attendance_reversals
Revises: 0016_lesson_sessions_attendance
"""

import sqlalchemy as sa

from alembic import op

revision = "0017_lesson_attendance_reversals"
down_revision = "0016_lesson_sessions_attendance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "lesson_attendance",
        sa.Column("reversal_ledger_id", sa.Uuid(), nullable=True),
    )
    op.create_unique_constraint(
        "uq_lesson_attendance_reversal_ledger",
        "lesson_attendance",
        ["reversal_ledger_id"],
    )
    op.create_foreign_key(
        "fk_lesson_attendance_reversal_ledger",
        "lesson_attendance",
        "lesson_hour_ledger",
        ["reversal_ledger_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.add_column(
        "lesson_attendance",
        sa.Column("reversed_by", sa.Uuid(), nullable=True),
    )
    op.add_column(
        "lesson_attendance",
        sa.Column("reversed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_lesson_attendance_reversed_by",
        "lesson_attendance",
        "users",
        ["reversed_by"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_lesson_attendance_reversed_by", "lesson_attendance", type_="foreignkey"
    )
    op.drop_column("lesson_attendance", "reversed_at")
    op.drop_column("lesson_attendance", "reversed_by")
    op.drop_constraint(
        "fk_lesson_attendance_reversal_ledger", "lesson_attendance", type_="foreignkey"
    )
    op.drop_constraint("uq_lesson_attendance_reversal_ledger", "lesson_attendance", type_="unique")
    op.drop_column("lesson_attendance", "reversal_ledger_id")
