"""Add a per-claim lease token to prevent stale workers completing re-claimed jobs.

Revision ID: 0008_judge_job_claim_token
Revises: 0007_judge_jobs
"""

import sqlalchemy as sa

from alembic import op

revision = "0008_judge_job_claim_token"
down_revision = "0007_judge_jobs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "judge_jobs",
        sa.Column("claim_token", sa.Uuid(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("judge_jobs", "claim_token")
