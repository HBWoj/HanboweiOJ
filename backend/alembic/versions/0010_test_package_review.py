"""Add independent test-package review state and audit history.

Revision ID: 0010_test_package_review
Revises: 0009_assignment_submission_index
"""

import sqlalchemy as sa

from alembic import op

revision = "0010_test_package_review"
down_revision = "0009_assignment_submission_index"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "test_packages",
        sa.Column(
            "review_status",
            sa.String(length=16),
            server_default="pending",
            nullable=False,
        ),
    )
    op.create_check_constraint(
        "ck_test_packages_review_status",
        "test_packages",
        "review_status IN ('pending', 'approved', 'rejected')",
    )
    op.create_table(
        "test_package_reviews",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("test_package_id", sa.Uuid(), nullable=False),
        sa.Column("reviewer_id", sa.Uuid(), nullable=False),
        sa.Column("decision", sa.String(length=16), nullable=False),
        sa.Column("notes", sa.Text(), server_default="", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "decision IN ('approved', 'rejected')",
            name="ck_test_package_reviews_decision",
        ),
        sa.ForeignKeyConstraint(
            ["test_package_id"],
            ["test_packages.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["reviewer_id"],
            ["users.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_test_package_reviews_package_created",
        "test_package_reviews",
        ["test_package_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_test_package_reviews_package_created",
        table_name="test_package_reviews",
    )
    op.drop_table("test_package_reviews")
    op.drop_constraint(
        "ck_test_packages_review_status",
        "test_packages",
        type_="check",
    )
    op.drop_column("test_packages", "review_status")
