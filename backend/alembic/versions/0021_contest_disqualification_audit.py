"""Add auditable contest participant disqualification metadata.

Revision ID: 0021_contest_disqualification_audit
Revises: 0020_lesson_alloc_guards
"""

from alembic import op
import sqlalchemy as sa

revision = "0021_contest_disqualification_audit"
down_revision = "0020_lesson_alloc_guards"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "contest_participants",
        sa.Column("disqualified_by", sa.Uuid(), nullable=True),
    )
    op.add_column(
        "contest_participants",
        sa.Column("disqualified_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "contest_participants",
        sa.Column("disqualification_reason", sa.String(length=500), nullable=True),
    )
    op.create_foreign_key(
        "fk_contest_participants_disqualified_by_users",
        "contest_participants",
        "users",
        ["disqualified_by"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        "ck_contest_participant_disqualification_audit",
        "contest_participants",
        "(disqualified_by IS NULL AND disqualified_at IS NULL AND disqualification_reason IS NULL) "
        "OR (status = 'disqualified' AND disqualified_by IS NOT NULL "
        "AND disqualified_at IS NOT NULL AND disqualification_reason IS NOT NULL "
        "AND length(disqualification_reason) BETWEEN 3 AND 500)",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_contest_participant_disqualification_audit",
        "contest_participants",
        type_="check",
    )
    op.drop_constraint(
        "fk_contest_participants_disqualified_by_users",
        "contest_participants",
        type_="foreignkey",
    )
    op.drop_column("contest_participants", "disqualification_reason")
    op.drop_column("contest_participants", "disqualified_at")
    op.drop_column("contest_participants", "disqualified_by")
