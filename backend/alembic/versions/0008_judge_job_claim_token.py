"""Add a per-claim lease token and enforce judge-job lease invariants.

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
    op.create_check_constraint(
        "ck_judge_jobs_lease_consistency",
        "judge_jobs",
        "(status = 'claimed' AND locked_at IS NOT NULL AND claim_token IS NOT NULL) "
        "OR (status != 'claimed' AND locked_at IS NULL AND claim_token IS NULL)",
    )
    op.create_check_constraint(
        "ck_judge_jobs_completed_at",
        "judge_jobs",
        "status != 'completed' OR completed_at IS NOT NULL",
    )


def downgrade() -> None:
    op.drop_constraint("ck_judge_jobs_completed_at", "judge_jobs", type_="check")
    op.drop_constraint("ck_judge_jobs_lease_consistency", "judge_jobs", type_="check")
    op.drop_column("judge_jobs", "claim_token")
