"""Enforce unique contest problem labels.

Revision ID: 0006_contest_problem_label
Revises: 0005_contest_scoring_config
"""

from alembic import op

revision = "0006_contest_problem_label"
down_revision = "0005_contest_scoring_config"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_contest_problem_label",
        "contest_problems",
        ["contest_id", "label"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_contest_problem_label",
        "contest_problems",
        type_="unique",
    )
