"""Add scheduled lesson sessions and per-student attendance.

Revision ID: 0016_lesson_sessions_attendance
Revises: 0015_lesson_hour_ledger
"""

import sqlalchemy as sa

from alembic import op

revision = "0016_lesson_sessions_attendance"
down_revision = "0015_lesson_hour_ledger"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lesson_sessions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("classroom_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("unit_cost_minutes", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="scheduled"),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "length(title) BETWEEN 1 AND 200", name="ck_lesson_sessions_title_length"
        ),
        sa.CheckConstraint("ends_at > starts_at", name="ck_lesson_sessions_end_after_start"),
        sa.CheckConstraint(
            "unit_cost_minutes BETWEEN 1 AND 600", name="ck_lesson_sessions_unit_cost_range"
        ),
        sa.CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')", name="ck_lesson_sessions_status"
        ),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_lesson_sessions_classroom_starts", "lesson_sessions", ["classroom_id", "starts_at"]
    )
    op.create_table(
        "lesson_attendance",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("ledger_id", sa.Uuid(), nullable=True),
        sa.Column("confirmed_by", sa.Uuid(), nullable=True),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'attended', 'excused', 'absent', 'cancelled')",
            name="ck_lesson_attendance_status",
        ),
        sa.ForeignKeyConstraint(["session_id"], ["lesson_sessions.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["student_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["ledger_id"], ["lesson_hour_ledger.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["confirmed_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "session_id", "student_id", name="uq_lesson_attendance_session_student"
        ),
        sa.UniqueConstraint("ledger_id", name="uq_lesson_attendance_ledger"),
    )
    op.create_index("ix_lesson_attendance_student", "lesson_attendance", ["student_id"])


def downgrade() -> None:
    op.drop_index("ix_lesson_attendance_student", table_name="lesson_attendance")
    op.drop_table("lesson_attendance")
    op.drop_index("ix_lesson_sessions_classroom_starts", table_name="lesson_sessions")
    op.drop_table("lesson_sessions")
