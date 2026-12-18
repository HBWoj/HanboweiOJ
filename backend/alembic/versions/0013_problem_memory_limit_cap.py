"""Cap per-problem memory limits at 4096 MiB.

Revision ID: 0013_problem_memory_limit_cap
Revises: 0012_lesson_progress
"""

from alembic import op

revision = "0013_problem_memory_limit_cap"
down_revision = "0012_lesson_progress"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Existing problem metadata may exceed the new policy ceiling. Clamp it
    # before adding the constraint so existing databases remain migratable.
    op.execute(
        "UPDATE problem_versions SET memory_limit_mb = 4096 "
        "WHERE memory_limit_mb > 4096"
    )
    with op.batch_alter_table("problem_versions") as batch_op:
        batch_op.drop_constraint("ck_problem_versions_memory_limit", type_="check")
        batch_op.create_check_constraint(
            "ck_problem_versions_memory_limit",
            "memory_limit_mb BETWEEN 16 AND 4096",
        )


def downgrade() -> None:
    with op.batch_alter_table("problem_versions") as batch_op:
        batch_op.drop_constraint("ck_problem_versions_memory_limit", type_="check")
        batch_op.create_check_constraint(
            "ck_problem_versions_memory_limit",
            "memory_limit_mb BETWEEN 16 AND 1048576",
        )
