"""Record auditable teacher/admin lesson-session cancellations.

Revision ID: 0021_lesson_session_cancel_audit
Revises: 0020_lesson_alloc_guards
"""

import sqlalchemy as sa

from alembic import op

revision = "0021_lesson_session_cancel_audit"
down_revision = "0020_lesson_alloc_guards"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "lesson_sessions",
        sa.Column("cancelled_by", sa.Uuid(), nullable=True),
    )
    op.add_column(
        "lesson_sessions",
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "lesson_sessions",
        sa.Column("cancellation_reason", sa.String(length=500), nullable=True),
    )
    op.create_foreign_key(
        "fk_lesson_sessions_cancelled_by_users",
        "lesson_sessions",
        "users",
        ["cancelled_by"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        "ck_lesson_sessions_cancellation_audit_complete",
        "lesson_sessions",
        "(cancelled_by IS NULL AND cancelled_at IS NULL AND cancellation_reason IS NULL) "
        "OR (status = 'cancelled' AND cancelled_by IS NOT NULL AND cancelled_at IS NOT NULL "
        "AND cancellation_reason IS NOT NULL "
        "AND length(cancellation_reason) BETWEEN 3 AND 500)",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_lesson_sessions_cancellation_audit_complete",
        "lesson_sessions",
        type_="check",
    )
    op.drop_constraint(
        "fk_lesson_sessions_cancelled_by_users",
        "lesson_sessions",
        type_="foreignkey",
    )
    op.drop_column("lesson_sessions", "cancellation_reason")
    op.drop_column("lesson_sessions", "cancelled_at")
    op.drop_column("lesson_sessions", "cancelled_by")
