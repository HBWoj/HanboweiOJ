"""Create the first OJ domain tables.

Revision ID: 0004_oj_domain
Revises: 0003_user_sessions

The SQLAlchemy Table definitions are the single source of truth for these initial
domain tables. Existing account/session tables are deliberately excluded.
"""

from alembic import op

from app import domain_models  # noqa: F401 - register domain metadata
from app import models  # noqa: F401 - register user foreign-key target
from app.db import Base

revision = "0004_oj_domain"
down_revision = "0003_user_sessions"
branch_labels = None
depends_on = None

_TABLE_NAMES = (
    "problems",
    "problem_versions",
    "test_packages",
    "classrooms",
    "classroom_memberships",
    "assignments",
    "contests",
    "contest_problems",
    "contest_participants",
    "submissions",
    "submission_test_results",
    "contest_problem_scores",
)


def upgrade() -> None:
    bind = op.get_bind()
    for table in Base.metadata.sorted_tables:
        if table.name in _TABLE_NAMES:
            table.create(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    for table in reversed(Base.metadata.sorted_tables):
        if table.name in _TABLE_NAMES:
            table.drop(bind=bind, checkfirst=True)
