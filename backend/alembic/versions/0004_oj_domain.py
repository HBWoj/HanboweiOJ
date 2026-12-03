"""Create the first OJ domain tables.

Revision ID: 0004_oj_domain
Revises: 0003_user_sessions

This migration is intentionally self-contained. Do not import live ORM metadata here:
historical migrations must not change when application models evolve.
"""

import sqlalchemy as sa

from alembic import op

revision = "0004_oj_domain"
down_revision = "0003_user_sessions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "problems",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("length(slug) BETWEEN 2 AND 100", name="ck_problems_slug_length"),
        sa.CheckConstraint(
            "status IN ('draft', 'review', 'published', 'archived')",
            name="ck_problems_status",
        ),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_problems_slug"),
    )
    op.create_index("ix_problems_status", "problems", ["status"], unique=False)

    op.create_table(
        "classrooms",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("teacher_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("join_code_hash", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "status IN ('active', 'archived')",
            name="ck_classrooms_status",
        ),
        sa.ForeignKeyConstraint(["teacher_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("join_code_hash"),
    )
    op.create_index("ix_classrooms_teacher_id", "classrooms", ["teacher_id"], unique=False)

    op.create_table(
        "contests",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("mode", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("penalty_minutes", sa.Integer(), nullable=False),
        sa.Column("freeze_minutes", sa.Integer(), nullable=False),
        sa.Column("is_public", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("mode IN ('oi', 'acm', 'custom')", name="ck_contests_mode"),
        sa.CheckConstraint(
            "status IN ('draft', 'scheduled', 'running', 'ended', 'cancelled')",
            name="ck_contests_status",
        ),
        sa.CheckConstraint("ends_at > starts_at", name="ck_contests_time_window"),
        sa.CheckConstraint("penalty_minutes >= 0", name="ck_contests_penalty_nonnegative"),
        sa.CheckConstraint("freeze_minutes >= 0", name="ck_contests_freeze_nonnegative"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_contests_status_starts_at",
        "contests",
        ["status", "starts_at"],
        unique=False,
    )
    op.create_index("ix_contests_creator_id", "contests", ["created_by"], unique=False)

    op.create_table(
        "problem_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("problem_id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("statement_md", sa.Text(), nullable=False),
        sa.Column("input_format", sa.Text(), nullable=False),
        sa.Column("output_format", sa.Text(), nullable=False),
        sa.Column("constraints_text", sa.Text(), nullable=False),
        sa.Column("samples", sa.JSON(), nullable=False),
        sa.Column("time_limit_ms", sa.Integer(), nullable=False),
        sa.Column("memory_limit_mb", sa.Integer(), nullable=False),
        sa.Column("knowledge_point_ids", sa.JSON(), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("difficulty", sa.String(length=32), nullable=True),
        sa.Column("source_license", sa.String(length=200), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("version >= 1", name="ck_problem_versions_version_positive"),
        sa.CheckConstraint(
            "time_limit_ms BETWEEN 100 AND 60000",
            name="ck_problem_versions_time_limit",
        ),
        sa.CheckConstraint(
            "memory_limit_mb BETWEEN 16 AND 1048576",
            name="ck_problem_versions_memory_limit",
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'review', 'published', 'archived')",
            name="ck_problem_versions_status",
        ),
        sa.ForeignKeyConstraint(["problem_id"], ["problems.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("problem_id", "version", name="uq_problem_versions_problem_version"),
    )
    op.create_index(
        "ix_problem_versions_problem_id",
        "problem_versions",
        ["problem_id"],
        unique=False,
    )

    op.create_table(
        "classroom_memberships",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("classroom_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "joined_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "status IN ('active', 'left', 'removed')",
            name="ck_classroom_membership_status",
        ),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("classroom_id", "student_id", name="uq_classroom_membership"),
    )
    op.create_index(
        "ix_classroom_memberships_student_id",
        "classroom_memberships",
        ["student_id"],
        unique=False,
    )

    op.create_table(
        "test_packages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("problem_version_id", sa.Uuid(), nullable=False),
        sa.Column("storage_key", sa.String(length=500), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("manifest", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("length(sha256) = 64", name="ck_test_packages_sha256_length"),
        sa.CheckConstraint(
            "status IN ('pending', 'verified', 'disabled')",
            name="ck_test_packages_status",
        ),
        sa.ForeignKeyConstraint(
            ["problem_version_id"],
            ["problem_versions.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("problem_version_id", name="uq_test_packages_problem_version"),
    )

    op.create_table(
        "assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("classroom_id", sa.Uuid(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column("problem_version_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("available_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'closed')",
            name="ck_assignments_status",
        ),
        sa.CheckConstraint(
            "available_at IS NULL OR due_at IS NULL OR due_at > available_at",
            name="ck_assignments_due_after_available",
        ),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["problem_version_id"],
            ["problem_versions.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_assignments_classroom_id", "assignments", ["classroom_id"], unique=False)
    op.create_index("ix_assignments_due_at", "assignments", ["due_at"], unique=False)

    op.create_table(
        "contest_problems",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("contest_id", sa.Uuid(), nullable=False),
        sa.Column("problem_version_id", sa.Uuid(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=8), nullable=False),
        sa.Column("max_score", sa.Integer(), nullable=False),
        sa.Column("partial_score_enabled", sa.Boolean(), nullable=False),
        sa.CheckConstraint("display_order >= 1", name="ck_contest_problem_order_positive"),
        sa.CheckConstraint("max_score > 0", name="ck_contest_problem_max_score_positive"),
        sa.CheckConstraint(
            "partial_score_enabled IN (TRUE, FALSE)",
            name="ck_contest_problem_partial_score",
        ),
        sa.ForeignKeyConstraint(["contest_id"], ["contests.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["problem_version_id"],
            ["problem_versions.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("contest_id", "problem_version_id", name="uq_contest_problem_version"),
        sa.UniqueConstraint("contest_id", "display_order", name="uq_contest_problem_order"),
        sa.UniqueConstraint("contest_id", "label", name="uq_contest_problem_label"),
    )
    op.create_index(
        "ix_contest_problems_contest_id",
        "contest_problems",
        ["contest_id"],
        unique=False,
    )

    op.create_table(
        "submissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("problem_version_id", sa.Uuid(), nullable=False),
        sa.Column("assignment_id", sa.Uuid(), nullable=True),
        sa.Column("contest_id", sa.Uuid(), nullable=True),
        sa.Column("language", sa.String(length=32), nullable=False),
        sa.Column("source_code", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("time_used_ms", sa.Integer(), nullable=True),
        sa.Column("memory_used_kb", sa.Integer(), nullable=True),
        sa.Column("public_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("judged_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('queued', 'compiling', 'judging', 'accepted', 'wrong_answer', "
            "'time_limit_exceeded', 'memory_limit_exceeded', 'runtime_error', "
            "'compile_error', 'system_error')",
            name="ck_submissions_status",
        ),
        sa.CheckConstraint("score >= 0", name="ck_submissions_score_nonnegative"),
        sa.CheckConstraint(
            "time_used_ms IS NULL OR time_used_ms >= 0",
            name="ck_submissions_time_nonnegative",
        ),
        sa.CheckConstraint(
            "memory_used_kb IS NULL OR memory_used_kb >= 0",
            name="ck_submissions_memory_nonnegative",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["problem_version_id"],
            ["problem_versions.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["assignment_id"], ["assignments.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["contest_id"], ["contests.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_submissions_user_created",
        "submissions",
        ["user_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_submissions_problem_created",
        "submissions",
        ["problem_version_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_submissions_status_created",
        "submissions",
        ["status", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_submissions_contest_user",
        "submissions",
        ["contest_id", "user_id"],
        unique=False,
    )

    op.create_table(
        "submission_test_results",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("submission_id", sa.Uuid(), nullable=False),
        sa.Column("test_index", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("time_used_ms", sa.Integer(), nullable=True),
        sa.Column("memory_used_kb", sa.Integer(), nullable=True),
        sa.Column("public_message", sa.Text(), nullable=True),
        sa.CheckConstraint("test_index >= 1", name="ck_submission_test_index_positive"),
        sa.CheckConstraint("score >= 0", name="ck_submission_test_score_nonnegative"),
        sa.ForeignKeyConstraint(["submission_id"], ["submissions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("submission_id", "test_index", name="uq_submission_test_index"),
    )
    op.create_index(
        "ix_submission_test_results_submission_id",
        "submission_test_results",
        ["submission_id"],
        unique=False,
    )

    op.create_table(
        "contest_participants",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("contest_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column(
            "registered_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('registered', 'withdrawn', 'disqualified')",
            name="ck_contest_participant_status",
        ),
        sa.ForeignKeyConstraint(["contest_id"], ["contests.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("contest_id", "user_id", name="uq_contest_participant"),
    )
    op.create_index(
        "ix_contest_participants_user_id",
        "contest_participants",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "contest_problem_scores",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("contest_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("contest_problem_id", sa.Uuid(), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("penalty_seconds", sa.Integer(), nullable=False),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("score >= 0", name="ck_contest_problem_score_nonnegative"),
        sa.CheckConstraint("attempts >= 0", name="ck_contest_problem_attempts_nonnegative"),
        sa.CheckConstraint("penalty_seconds >= 0", name="ck_contest_problem_penalty_nonnegative"),
        sa.ForeignKeyConstraint(["contest_id"], ["contests.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["contest_problem_id"], ["contest_problems.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "contest_id",
            "user_id",
            "contest_problem_id",
            name="uq_contest_problem_score",
        ),
    )
    op.create_index(
        "ix_contest_problem_scores_contest_user",
        "contest_problem_scores",
        ["contest_id", "user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_contest_problem_scores_contest_user", table_name="contest_problem_scores")
    op.drop_table("contest_problem_scores")
    op.drop_index("ix_contest_participants_user_id", table_name="contest_participants")
    op.drop_table("contest_participants")
    op.drop_index(
        "ix_submission_test_results_submission_id",
        table_name="submission_test_results",
    )
    op.drop_table("submission_test_results")
    op.drop_index("ix_submissions_contest_user", table_name="submissions")
    op.drop_index("ix_submissions_status_created", table_name="submissions")
    op.drop_index("ix_submissions_problem_created", table_name="submissions")
    op.drop_index("ix_submissions_user_created", table_name="submissions")
    op.drop_table("submissions")
    op.drop_index("ix_contest_problems_contest_id", table_name="contest_problems")
    op.drop_table("contest_problems")
    op.drop_index("ix_assignments_due_at", table_name="assignments")
    op.drop_index("ix_assignments_classroom_id", table_name="assignments")
    op.drop_table("assignments")
    op.drop_table("test_packages")
    op.drop_index("ix_classroom_memberships_student_id", table_name="classroom_memberships")
    op.drop_table("classroom_memberships")
    op.drop_index("ix_problem_versions_problem_id", table_name="problem_versions")
    op.drop_table("problem_versions")
    op.drop_index("ix_contests_creator_id", table_name="contests")
    op.drop_index("ix_contests_status_starts_at", table_name="contests")
    op.drop_table("contests")
    op.drop_index("ix_classrooms_teacher_id", table_name="classrooms")
    op.drop_table("classrooms")
    op.drop_index("ix_problems_status", table_name="problems")
    op.drop_table("problems")
