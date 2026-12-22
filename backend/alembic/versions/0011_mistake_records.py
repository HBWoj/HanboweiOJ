"""Create student-owned mistake archive and review metadata.

Revision ID: 0011_mistake_records
Revises: 0010_test_package_review
"""

import sqlalchemy as sa

from alembic import op

revision = "0011_mistake_records"
down_revision = "0010_test_package_review"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mistake_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column(
            "review_status",
            sa.String(length=16),
            server_default="needs_review",
            nullable=False,
        ),
        sa.Column("note", sa.Text(), server_default="", nullable=False),
        sa.Column("next_review_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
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
            "review_status IN ('needs_review', 'reviewing', 'mastered', 'dismissed')",
            name="ck_mistake_records_review_status",
        ),
        sa.CheckConstraint(
            "length(note) <= 2000",
            name="ck_mistake_records_note_length",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["submission_id"],
            ["submissions.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "submission_id",
            name="uq_mistake_records_user_submission",
        ),
    )
    op.create_index(
        "ix_mistake_records_user_status_due",
        "mistake_records",
        ["user_id", "review_status", "next_review_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_mistake_records_user_status_due",
        table_name="mistake_records",
    )
    op.drop_table("mistake_records")
