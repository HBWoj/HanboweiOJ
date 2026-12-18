"""Persist the scoring algorithm version used by each contest.

Revision ID: 0014_contest_scoring_version
Revises: 0013_problem_memory_limit_cap
"""

import sqlalchemy as sa

from alembic import op

revision = "0014_contest_scoring_version"
down_revision = "0013_problem_memory_limit_cap"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "contests",
        sa.Column("scoring_version", sa.String(length=16), server_default="1", nullable=False),
    )
    op.create_check_constraint(
        "ck_contests_scoring_version_length",
        "contests",
        "length(scoring_version) BETWEEN 1 AND 16",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_contests_scoring_version_length",
        "contests",
        type_="check",
    )
    op.drop_column("contests", "scoring_version")
