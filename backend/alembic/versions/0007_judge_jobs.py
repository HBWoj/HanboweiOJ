"""Create the durable judge-job outbox table.

Revision ID: 0007_judge_jobs
Revises: 0005_contest_scoring_config
"""

import sqlalchemy as sa

from alembic import op

revision = "0007_judge_jobs"
down_revision = "0005_contest_scoring_config"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "judge_jobs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column(
            "available_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'claimed', 'completed', 'failed')",
            name="ck_judge_jobs_status",
        ),
        sa.CheckConstraint("attempts >= 0", name="ck_judge_jobs_attempts_nonnegative"),
        sa.ForeignKeyConstraint(["submission_id"], ["submissions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("submission_id", name="uq_judge_jobs_submission"),
    )
    op.create_index(
        "ix_judge_jobs_status_available",
        "judge_jobs",
        ["status", "available_at"],
        unique=False,
    )
    op.create_index(
        "ix_judge_jobs_status_locked",
        "judge_jobs",
        ["status", "locked_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_judge_jobs_status_locked", table_name="judge_jobs")
    op.drop_index("ix_judge_jobs_status_available", table_name="judge_jobs")
    op.drop_table("judge_jobs")
