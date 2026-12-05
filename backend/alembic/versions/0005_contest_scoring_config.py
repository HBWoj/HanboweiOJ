"""Add contest scoring configuration.

Revision ID: 0005_contest_scoring_config
Revises: 0004_oj_domain
"""

import sqlalchemy as sa

from alembic import op

revision = "0005_contest_scoring_config"
down_revision = "0004_oj_domain"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "contests",
        sa.Column(
            "scoring_config",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'"),
        ),
    )


def downgrade() -> None:
    op.drop_column("contests", "scoring_config")
