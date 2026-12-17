"""Track per-user completion of curriculum lessons.

Revision ID: 0012_lesson_progress
Revises: 0011_mistake_records
"""

import sqlalchemy as sa

from alembic import op

revision = "0012_lesson_progress"
down_revision = "0011_mistake_records"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lesson_progress",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("lesson_id", sa.String(length=200), nullable=False),
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "length(lesson_id) BETWEEN 1 AND 200",
            name="ck_lesson_progress_id_length",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "lesson_id",
            name="uq_lesson_progress_user_lesson",
        ),
    )
    op.create_index(
        "ix_lesson_progress_user_completed",
        "lesson_progress",
        ["user_id", "completed_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_lesson_progress_user_completed", table_name="lesson_progress")
    op.drop_table("lesson_progress")
