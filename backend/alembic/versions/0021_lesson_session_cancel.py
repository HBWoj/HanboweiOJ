"""Persist audit metadata for explicit lesson-session cancellation.

Revision ID: 0021_lesson_session_cancel
Revises: 0020_lesson_alloc_guards
"""

import sqlalchemy as sa

from alembic import op

revision = "0021_lesson_session_cancel"
down_revision = "0020_lesson_alloc_guards"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "lesson_sessions",
        sa.Column("cancellation_reason", sa.String(length=500), nullable=True),
    )
    op.add_column(
        "lesson_sessions",
        sa.Column(
            "cancelled_by",
            sa.Uuid(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=True,
        ),
    )
    op.add_column(
        "lesson_sessions",
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("lesson_sessions", "cancelled_at")
    op.drop_column("lesson_sessions", "cancelled_by")
    op.drop_column("lesson_sessions", "cancellation_reason")
