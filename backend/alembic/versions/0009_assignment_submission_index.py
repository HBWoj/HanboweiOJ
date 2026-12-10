"""Index assignment submissions for efficient progress aggregation.

Revision ID: 0009_assignment_submission_index
Revises: 0008_judge_job_claim_token
"""

from alembic import op

revision = "0009_assignment_submission_index"
down_revision = "0008_judge_job_claim_token"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_submissions_assignment_user_created",
        "submissions",
        ["assignment_id", "user_id", "created_at", "id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_submissions_assignment_user_created",
        table_name="submissions",
    )
