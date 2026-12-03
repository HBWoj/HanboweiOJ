from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import domain_models  # noqa: F401 - register domain tables
from app.db import Base
from app.domain_models import (
    Assignment,
    Classroom,
    Contest,
    ContestParticipant,
    ContestProblem,
    Problem,
    ProblemVersion,
    Submission,
)
from app.domain_models import TestPackage as ProblemTestPackage
from app.models import User, UserRole


def make_engine():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    return engine


def make_user(session: Session, username: str, role: str = UserRole.STUDENT.value) -> User:
    user = User(
        username=username,
        display_name=username,
        password_hash="test-hash",
        role=role,
    )
    session.add(user)
    session.flush()
    return user


def test_problem_version_and_test_package_keep_only_restricted_storage_reference():
    engine = make_engine()
    with Session(engine) as session:
        owner = make_user(session, "teacher001", UserRole.TEACHER.value)
        problem = Problem(slug="array-sum", title="数组求和", owner_id=owner.id)
        session.add(problem)
        session.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="计算两个整数之和。",
            input_format="两个整数",
            output_format="一个整数",
            constraints_text="整数范围内",
            samples=[{"input": "1 2", "output": "3"}],
            knowledge_point_ids=["basic-io"],
            tags=["入门"],
        )
        session.add(version)
        session.flush()
        package = ProblemTestPackage(
            problem_version_id=version.id,
            storage_key="restricted/problems/array-sum/v1",
            sha256="a" * 64,
            manifest={"test_count": 3, "version": 1},
        )
        session.add(package)
        session.commit()

        saved = session.scalar(select(ProblemVersion).where(ProblemVersion.id == version.id))
        assert saved is not None
        assert saved.samples[0]["output"] == "3"
        assert package.storage_key.startswith("restricted/")
        assert "tests" not in package.manifest

    engine.dispose()


def test_contest_problem_submission_and_participant_relations():
    engine = make_engine()
    with Session(engine) as session:
        teacher = make_user(session, "teacher002", UserRole.TEACHER.value)
        student = make_user(session, "student001")
        problem = Problem(slug="max-number", title="最大值", owner_id=teacher.id)
        session.add(problem)
        session.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="输出较大的数。",
            input_format="两个整数",
            output_format="较大整数",
            constraints_text="绝对值不超过1000",
        )
        session.add(version)
        session.flush()
        now = datetime.now(UTC)
        contest = Contest(
            created_by=teacher.id,
            title="周末模拟赛",
            mode="oi",
            starts_at=now,
            ends_at=now + timedelta(hours=2),
        )
        session.add(contest)
        session.flush()
        contest_problem = ContestProblem(
            contest_id=contest.id,
            problem_version_id=version.id,
            display_order=1,
            label="A",
            max_score=100,
            partial_score_enabled=True,
        )
        participant = ContestParticipant(contest_id=contest.id, user_id=student.id)
        session.add_all([contest_problem, participant])
        session.flush()
        submission = Submission(
            user_id=student.id,
            problem_version_id=version.id,
            contest_id=contest.id,
            language="cpp17",
            source_code="#include <iostream>\nint main(){return 0;}",
            status="queued",
        )
        session.add(submission)
        session.commit()

        saved = session.scalar(select(Submission).where(Submission.id == submission.id))
        assert saved is not None
        assert saved.contest_id == contest.id
        assert participant.status == "registered"
        assert contest_problem.partial_score_enabled is True

    engine.dispose()


def test_problem_slug_must_be_unique():
    engine = make_engine()
    with Session(engine) as session:
        first = Problem(slug="duplicate", title="第一题")
        second = Problem(slug="duplicate", title="第二题")
        session.add(first)
        session.commit()
        session.add(second)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    engine.dispose()


def test_problem_version_number_must_be_positive():
    engine = make_engine()
    with Session(engine) as session:
        problem = Problem(slug="version-check", title="版本检查")
        session.add(problem)
        session.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=0,
            statement_md="题面",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
        )
        session.add(version)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    engine.dispose()


def test_test_package_hash_must_be_sha256_length():
    engine = make_engine()
    with Session(engine) as session:
        problem = Problem(slug="hash-check", title="哈希检查")
        session.add(problem)
        session.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="题面",
            input_format="输入",
            output_format="输出",
            constraints_text="范围",
        )
        session.add(version)
        session.flush()
        session.add(
            ProblemTestPackage(
                problem_version_id=version.id,
                storage_key="restricted/hash-check/v1",
                sha256="not-a-hash",
                manifest={"test_count": 1},
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    engine.dispose()


def test_assignment_due_date_must_follow_availability():
    engine = make_engine()
    with Session(engine) as session:
        teacher = make_user(session, "duedateteacher", UserRole.TEACHER.value)
        classroom = Classroom(teacher_id=teacher.id, name="Date Constraint")
        problem = Problem(slug="due-date-problem", title="Due Date Problem")
        session.add_all([classroom, problem])
        session.flush()
        version = ProblemVersion(
            problem_id=problem.id,
            version=1,
            statement_md="Statement",
            input_format="Input",
            output_format="Output",
            constraints_text="Constraints",
        )
        session.add(version)
        session.flush()
        now = datetime.now(UTC)
        session.add(
            Assignment(
                classroom_id=classroom.id,
                created_by=teacher.id,
                problem_version_id=version.id,
                title="Invalid time window",
                available_at=now + timedelta(hours=1),
                due_at=now,
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    engine.dispose()


def test_contest_freeze_duration_must_be_nonnegative():
    engine = make_engine()
    with Session(engine) as session:
        teacher = make_user(session, "freezeteacher", UserRole.TEACHER.value)
        now = datetime.now(UTC)
        session.add(
            Contest(
                created_by=teacher.id,
                title="Invalid Freeze",
                starts_at=now,
                ends_at=now + timedelta(hours=1),
                freeze_minutes=-1,
            )
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()
    engine.dispose()
