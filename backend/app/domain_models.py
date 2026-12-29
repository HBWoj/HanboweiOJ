"""Core OJ domain models: problems, submissions, classes, assignments and contests.

These models deliberately store test-package metadata only. Test files and reference
outputs belong in restricted object storage and are never served by student APIs.
Student source code is data; this module does not execute it.
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class ProblemStatus(str, enum.Enum):
    DRAFT = "draft"
    REVIEW = "review"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class SubmissionStatus(str, enum.Enum):
    QUEUED = "queued"
    COMPILING = "compiling"
    JUDGING = "judging"
    ACCEPTED = "accepted"
    WRONG_ANSWER = "wrong_answer"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"
    MEMORY_LIMIT_EXCEEDED = "memory_limit_exceeded"
    RUNTIME_ERROR = "runtime_error"
    COMPILE_ERROR = "compile_error"
    SYSTEM_ERROR = "system_error"


class ContestMode(str, enum.Enum):
    OI = "oi"
    ACM = "acm"
    CUSTOM = "custom"


class ContestStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    ENDED = "ended"
    CANCELLED = "cancelled"


class ClassStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class AssignmentStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CLOSED = "closed"


class Problem(Base):
    """Stable problem identity; immutable content lives in ProblemVersion."""

    __tablename__ = "problems"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_problems_slug"),
        CheckConstraint("length(slug) BETWEEN 2 AND 100", name="ck_problems_slug_length"),
        CheckConstraint(
            "status IN ('draft', 'review', 'published', 'archived')",
            name="ck_problems_status",
        ),
        Index("ix_problems_status", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ProblemStatus.DRAFT.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


MAX_PROBLEM_MEMORY_LIMIT_MB = 4096


class ProblemVersion(Base):
    """Versioned public statement and limits; no hidden test contents are stored here."""

    __tablename__ = "problem_versions"
    __table_args__ = (
        UniqueConstraint("problem_id", "version", name="uq_problem_versions_problem_version"),
        CheckConstraint("version >= 1", name="ck_problem_versions_version_positive"),
        CheckConstraint(
            "time_limit_ms BETWEEN 100 AND 60000", name="ck_problem_versions_time_limit"
        ),
        CheckConstraint(
            f"memory_limit_mb BETWEEN 16 AND {MAX_PROBLEM_MEMORY_LIMIT_MB}",
            name="ck_problem_versions_memory_limit",
        ),
        CheckConstraint(
            "status IN ('draft', 'review', 'published', 'archived')",
            name="ck_problem_versions_status",
        ),
        Index("ix_problem_versions_problem_id", "problem_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("problems.id", ondelete="CASCADE"), nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    statement_md: Mapped[str] = mapped_column(Text, nullable=False)
    input_format: Mapped[str] = mapped_column(Text, nullable=False)
    output_format: Mapped[str] = mapped_column(Text, nullable=False)
    constraints_text: Mapped[str] = mapped_column(Text, nullable=False)
    samples: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    time_limit_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=1000)
    memory_limit_mb: Mapped[int] = mapped_column(Integer, nullable=False, default=256)
    knowledge_point_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    tags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    difficulty: Mapped[str | None] = mapped_column(String(32), nullable=True)
    source_license: Mapped[str] = mapped_column(String(200), nullable=False, default="original")
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ProblemStatus.DRAFT.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class TestPackage(Base):
    """Restricted storage reference and integrity metadata for a version's test data."""

    __test__ = False  # SQLAlchemy model, not a pytest test class.

    __tablename__ = "test_packages"
    __table_args__ = (
        UniqueConstraint("problem_version_id", name="uq_test_packages_problem_version"),
        CheckConstraint("length(sha256) = 64", name="ck_test_packages_sha256_length"),
        CheckConstraint(
            "status IN ('pending', 'verified', 'disabled')", name="ck_test_packages_status"
        ),
        CheckConstraint(
            "review_status IN ('pending', 'approved', 'rejected')",
            name="ck_test_packages_review_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    problem_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("problem_versions.id", ondelete="CASCADE"), nullable=False
    )
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    manifest: Mapped[dict] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    review_status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class TestPackageReview(Base):
    """Append-only audit record for an independent test-package review."""

    __tablename__ = "test_package_reviews"
    __table_args__ = (
        CheckConstraint(
            "decision IN ('approved', 'rejected')",
            name="ck_test_package_reviews_decision",
        ),
        Index(
            "ix_test_package_reviews_package_created",
            "test_package_id",
            "created_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    test_package_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("test_packages.id", ondelete="CASCADE"), nullable=False
    )
    reviewer_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    decision: Mapped[str] = mapped_column(String(16), nullable=False)
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Classroom(Base):
    """Teacher-owned class."""

    __tablename__ = "classrooms"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'archived')", name="ck_classrooms_status"),
        Index("ix_classrooms_teacher_id", "teacher_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    join_code_hash: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ClassStatus.ACTIVE.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ClassroomMembership(Base):
    """A student's membership in a classroom; historical memberships are retained."""

    __tablename__ = "classroom_memberships"
    __table_args__ = (
        UniqueConstraint("classroom_id", "student_id", name="uq_classroom_membership"),
        CheckConstraint(
            "status IN ('active', 'left', 'removed')", name="ck_classroom_membership_status"
        ),
        Index("ix_classroom_memberships_student_id", "student_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    classroom_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("classrooms.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="active")
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Assignment(Base):
    """Teacher assignment attached to a class and a pinned problem version."""

    __tablename__ = "assignments"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'published', 'closed')", name="ck_assignments_status"),
        CheckConstraint(
            "available_at IS NULL OR due_at IS NULL OR due_at > available_at",
            name="ck_assignments_due_after_available",
        ),
        Index("ix_assignments_classroom_id", "classroom_id"),
        Index("ix_assignments_due_at", "due_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    classroom_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("classrooms.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    problem_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("problem_versions.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=AssignmentStatus.DRAFT.value
    )
    available_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Submission(Base):
    """Immutable source snapshot and mutable judge result for one attempt."""

    __tablename__ = "submissions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('queued', 'compiling', 'judging', 'accepted', 'wrong_answer', "
            "'time_limit_exceeded', 'memory_limit_exceeded', 'runtime_error', "
            "'compile_error', 'system_error')",
            name="ck_submissions_status",
        ),
        CheckConstraint("score >= 0", name="ck_submissions_score_nonnegative"),
        CheckConstraint(
            "time_used_ms IS NULL OR time_used_ms >= 0", name="ck_submissions_time_nonnegative"
        ),
        CheckConstraint(
            "memory_used_kb IS NULL OR memory_used_kb >= 0",
            name="ck_submissions_memory_nonnegative",
        ),
        Index("ix_submissions_user_created", "user_id", "created_at"),
        Index("ix_submissions_problem_created", "problem_version_id", "created_at"),
        Index("ix_submissions_status_created", "status", "created_at"),
        Index("ix_submissions_contest_user", "contest_id", "user_id"),
        Index(
            "ix_submissions_assignment_user_created",
            "assignment_id",
            "user_id",
            "created_at",
            "id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    problem_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("problem_versions.id", ondelete="RESTRICT"), nullable=False
    )
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("assignments.id", ondelete="SET NULL"), nullable=True
    )
    contest_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contests.id", ondelete="SET NULL"), nullable=True
    )
    language: Mapped[str] = mapped_column(String(32), nullable=False, default="cpp17")
    source_code: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default=SubmissionStatus.QUEUED.value
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    time_used_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    memory_used_kb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    public_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    judged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SubmissionTestResult(Base):
    """Per-test result metadata; never store hidden input/output in this table."""

    __tablename__ = "submission_test_results"
    __table_args__ = (
        UniqueConstraint("submission_id", "test_index", name="uq_submission_test_index"),
        CheckConstraint("test_index >= 1", name="ck_submission_test_index_positive"),
        CheckConstraint("score >= 0", name="ck_submission_test_score_nonnegative"),
        Index("ix_submission_test_results_submission_id", "submission_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False
    )
    test_index: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    time_used_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    memory_used_kb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    public_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class MistakeRecord(Base):
    """A student's private review record referencing one of their failed submissions."""

    __tablename__ = "mistake_records"
    __table_args__ = (
        UniqueConstraint("user_id", "submission_id", name="uq_mistake_records_user_submission"),
        CheckConstraint(
            "review_status IN ('needs_review', 'reviewing', 'mastered', 'dismissed')",
            name="ck_mistake_records_review_status",
        ),
        CheckConstraint("length(note) <= 2000", name="ck_mistake_records_note_length"),
        Index("ix_mistake_records_user_status_due", "user_id", "review_status", "next_review_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False
    )
    review_status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="needs_review", server_default="needs_review"
    )
    note: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Contest(Base):
    """A contest with an explicit scoring mode and frozen time window."""

    __tablename__ = "contests"
    __table_args__ = (
        CheckConstraint("mode IN ('oi', 'acm', 'custom')", name="ck_contests_mode"),
        CheckConstraint(
            "length(scoring_version) BETWEEN 1 AND 16",
            name="ck_contests_scoring_version_length",
        ),
        CheckConstraint(
            "status IN ('draft', 'scheduled', 'running', 'ended', 'cancelled')",
            name="ck_contests_status",
        ),
        CheckConstraint("ends_at > starts_at", name="ck_contests_time_window"),
        CheckConstraint("penalty_minutes >= 0", name="ck_contests_penalty_nonnegative"),
        CheckConstraint("freeze_minutes >= 0", name="ck_contests_freeze_nonnegative"),
        Index("ix_contests_status_starts_at", "status", "starts_at"),
        Index("ix_contests_creator_id", "created_by"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_by: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    mode: Mapped[str] = mapped_column(String(16), nullable=False, default=ContestMode.OI.value)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ContestStatus.DRAFT.value
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    penalty_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=20)
    freeze_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scoring_config: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    scoring_version: Mapped[str] = mapped_column(
        String(16), nullable=False, default="1", server_default="1"
    )
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ContestProblem(Base):
    """Contest-specific snapshot pointer and scoring configuration for a problem version."""

    __tablename__ = "contest_problems"
    __table_args__ = (
        UniqueConstraint("contest_id", "problem_version_id", name="uq_contest_problem_version"),
        UniqueConstraint("contest_id", "display_order", name="uq_contest_problem_order"),
        UniqueConstraint("contest_id", "label", name="uq_contest_problem_label"),
        CheckConstraint("display_order >= 1", name="ck_contest_problem_order_positive"),
        CheckConstraint("max_score > 0", name="ck_contest_problem_max_score_positive"),
        CheckConstraint(
            "partial_score_enabled IN (TRUE, FALSE)", name="ck_contest_problem_partial_score"
        ),
        Index("ix_contest_problems_contest_id", "contest_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    contest_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contests.id", ondelete="CASCADE"), nullable=False
    )
    problem_version_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("problem_versions.id", ondelete="RESTRICT"), nullable=False
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    label: Mapped[str] = mapped_column(String(8), nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    partial_score_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class ContestParticipant(Base):
    """Registered contestant; registration policy is enforced by contest services."""

    __tablename__ = "contest_participants"
    __table_args__ = (
        UniqueConstraint("contest_id", "user_id", name="uq_contest_participant"),
        CheckConstraint(
            "status IN ('registered', 'withdrawn', 'disqualified')",
            name="ck_contest_participant_status",
        ),
        Index("ix_contest_participants_user_id", "user_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    contest_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contests.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="registered")
    registered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ContestProblemScore(Base):
    """Materialized per-contesticipant/per-problem score used to build deterministic standings."""

    __tablename__ = "contest_problem_scores"
    __table_args__ = (
        UniqueConstraint(
            "contest_id", "user_id", "contest_problem_id", name="uq_contest_problem_score"
        ),
        CheckConstraint("score >= 0", name="ck_contest_problem_score_nonnegative"),
        CheckConstraint("attempts >= 0", name="ck_contest_problem_attempts_nonnegative"),
        CheckConstraint("penalty_seconds >= 0", name="ck_contest_problem_penalty_nonnegative"),
        Index("ix_contest_problem_scores_contest_user", "contest_id", "user_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    contest_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contests.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    contest_problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contest_problems.id", ondelete="CASCADE"), nullable=False
    )
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    penalty_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class JudgeJob(Base):
    """Durable database-backed outbox item for an asynchronous judge worker."""

    __tablename__ = "judge_jobs"
    __table_args__ = (
        UniqueConstraint("submission_id", name="uq_judge_jobs_submission"),
        CheckConstraint(
            "status IN ('pending', 'claimed', 'completed', 'failed')",
            name="ck_judge_jobs_status",
        ),
        CheckConstraint("attempts >= 0", name="ck_judge_jobs_attempts_nonnegative"),
        CheckConstraint(
            "(status = 'claimed' AND locked_at IS NOT NULL AND claim_token IS NOT NULL) "
            "OR (status != 'claimed' AND locked_at IS NULL AND claim_token IS NULL)",
            name="ck_judge_jobs_lease_consistency",
        ),
        CheckConstraint(
            "status != 'completed' OR completed_at IS NOT NULL",
            name="ck_judge_jobs_completed_at",
        ),
        Index("ix_judge_jobs_status_available", "status", "available_at"),
        Index("ix_judge_jobs_status_locked", "status", "locked_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    available_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    claim_token: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class LessonProgress(Base):
    """A user's completion marker for one published curriculum lesson."""

    __tablename__ = "lesson_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_lesson_progress_user_lesson"),
        CheckConstraint("length(lesson_id) BETWEEN 1 AND 200", name="ck_lesson_progress_id_length"),
        Index("ix_lesson_progress_user_completed", "user_id", "completed_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    lesson_id: Mapped[str] = mapped_column(String(200), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonHourAccount(Base):
    """Per-student lesson-hour balance, maintained atomically with its append-only ledger."""

    __tablename__ = "lesson_hour_accounts"
    __table_args__ = (
        CheckConstraint("balance_units >= 0", name="ck_lesson_hour_accounts_balance_nonnegative"),
        UniqueConstraint("student_id", name="uq_lesson_hour_accounts_student"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    balance_units: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    legacy_reconciliation_required: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class LessonHourAccountReconciliation(Base):
    """Append-only administrator attestation for a legacy aggregate balance."""

    __tablename__ = "lesson_hour_account_reconciliations"
    __table_args__ = (
        CheckConstraint(
            "verified_balance_units >= 0",
            name="ck_lesson_hour_reconciliation_verified_nonnegative",
        ),
        CheckConstraint(
            "package_balance_units >= 0",
            name="ck_lesson_hour_reconciliation_packages_nonnegative",
        ),
        Index("ix_lesson_hour_reconciliations_account_created", "account_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_accounts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    verified_balance_units: Mapped[int] = mapped_column(Integer, nullable=False)
    ledger_balance_units: Mapped[int] = mapped_column(Integer, nullable=False)
    package_balance_units: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    actor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonHourPackage(Base):
    """An auditable grant or purchase registration; payment processing is out of scope."""

    __tablename__ = "lesson_hour_packages"
    __table_args__ = (
        CheckConstraint("total_units > 0", name="ck_lesson_hour_packages_units_positive"),
        CheckConstraint(
            "length(source_type) BETWEEN 1 AND 24", name="ck_lesson_hour_packages_source"
        ),
        Index("ix_lesson_hour_packages_account_created", "account_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_accounts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    total_units: Mapped[int] = mapped_column(Integer, nullable=False)
    source_type: Mapped[str] = mapped_column(String(24), nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False, default="")
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonHourPackageBalance(Base):
    """Current available minutes for one package; changed only with ledger transactions."""

    __tablename__ = "lesson_hour_package_balances"
    __table_args__ = (
        CheckConstraint("remaining_units >= 0", name="ck_lesson_hour_package_balances_nonnegative"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    package_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_packages.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    remaining_units: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonHourLedgerAllocation(Base):
    """Immutable package-level attribution for a ledger movement; reversals point to originals."""

    __tablename__ = "lesson_hour_ledger_allocations"
    __table_args__ = (
        CheckConstraint("delta_units != 0", name="ck_lesson_hour_allocations_delta_nonzero"),
        UniqueConstraint(
            "ledger_id", "package_id", name="uq_lesson_hour_allocation_ledger_package"
        ),
        UniqueConstraint("reverses_allocation_id", name="uq_lesson_hour_allocation_reversal"),
        Index("ix_lesson_hour_allocations_package", "package_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ledger_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_ledger.id", ondelete="RESTRICT"),
        nullable=False,
    )
    package_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_packages.id", ondelete="RESTRICT"),
        nullable=False,
    )
    delta_units: Mapped[int] = mapped_column(Integer, nullable=False)
    reverses_allocation_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_ledger_allocations.id", ondelete="RESTRICT"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonHourLedger(Base):
    """Append-only lesson-hour movement; corrections must be compensating entries."""

    __tablename__ = "lesson_hour_ledger"
    __table_args__ = (
        CheckConstraint("delta_units != 0", name="ck_lesson_hour_ledger_delta_nonzero"),
        CheckConstraint(
            "balance_before_units >= 0", name="ck_lesson_hour_ledger_before_nonnegative"
        ),
        CheckConstraint("balance_after_units >= 0", name="ck_lesson_hour_ledger_after_nonnegative"),
        CheckConstraint(
            "balance_after_units = balance_before_units + delta_units",
            name="ck_lesson_hour_ledger_balance_math",
        ),
        UniqueConstraint("idempotency_key", name="uq_lesson_hour_ledger_idempotency"),
        Index("ix_lesson_hour_ledger_account_created", "account_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_accounts.id", ondelete="RESTRICT"),
        nullable=False,
    )
    package_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_packages.id", ondelete="RESTRICT"),
        nullable=True,
    )
    delta_units: Mapped[int] = mapped_column(Integer, nullable=False)
    balance_before_units: Mapped[int] = mapped_column(Integer, nullable=False)
    balance_after_units: Mapped[int] = mapped_column(Integer, nullable=False)
    entry_type: Mapped[str] = mapped_column(String(24), nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(100), nullable=False)
    actor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LessonSession(Base):
    """A scheduled class session with a fixed, auditable lesson-hour cost."""

    __tablename__ = "lesson_sessions"
    __table_args__ = (
        CheckConstraint("length(title) BETWEEN 1 AND 200", name="ck_lesson_sessions_title_length"),
        CheckConstraint("ends_at > starts_at", name="ck_lesson_sessions_end_after_start"),
        CheckConstraint(
            "unit_cost_minutes BETWEEN 1 AND 600",
            name="ck_lesson_sessions_unit_cost_range",
        ),
        CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')",
            name="ck_lesson_sessions_status",
        ),
        Index("ix_lesson_sessions_classroom_starts", "classroom_id", "starts_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    classroom_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("classrooms.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    unit_cost_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="scheduled")
    created_by: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    cancellation_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cancelled_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class LessonAttendance(Base):
    """Per-student attendance and the unique ledger entry created by confirmed attendance."""

    __tablename__ = "lesson_attendance"
    __table_args__ = (
        UniqueConstraint("session_id", "student_id", name="uq_lesson_attendance_session_student"),
        UniqueConstraint("ledger_id", name="uq_lesson_attendance_ledger"),
        UniqueConstraint("reversal_ledger_id", name="uq_lesson_attendance_reversal_ledger"),
        CheckConstraint(
            "status IN ('pending', 'attended', 'excused', 'absent', 'cancelled')",
            name="ck_lesson_attendance_status",
        ),
        Index("ix_lesson_attendance_student", "student_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("lesson_sessions.id", ondelete="RESTRICT"), nullable=False
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    ledger_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("lesson_hour_ledger.id", ondelete="RESTRICT"), nullable=True
    )
    reversal_ledger_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lesson_hour_ledger.id", ondelete="RESTRICT"),
        nullable=True,
    )
    reversed_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    reversed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    confirmed_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
