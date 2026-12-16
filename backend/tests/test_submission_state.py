import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import domain_models  # noqa: F401 - register domain tables
from app.db import Base
from app.domain_models import Problem, ProblemVersion, Submission
from app.models import User
from app.submission_state import transition_submission


def create_submission(session: Session) -> Submission:
    user = User(
        username="workerstudent",
        display_name="Worker Student",
        password_hash="test-hash",
        role="student",
    )
    session.add(user)
    session.flush()
    problem = Problem(slug="worker-problem", title="Worker Problem")
    session.add(problem)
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
    submission = Submission(
        user_id=user.id,
        problem_version_id=version.id,
        language="cpp17",
        source_code="int main() { return 0; }",
        status="queued",
    )
    session.add(submission)
    session.flush()
    return submission


def test_worker_can_claim_queued_submission_once():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        submission = create_submission(session)
        submission_id = submission.id
        session.commit()

        assert transition_submission(session, submission_id, "queued", "compiling")
        session.commit()
        assert not transition_submission(session, submission_id, "queued", "compiling")
        session.commit()

        saved = session.get(Submission, submission_id)
        assert saved is not None
        assert saved.status == "compiling"
    engine.dispose()


def test_submission_can_move_through_compile_and_judge_to_terminal():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        submission = create_submission(session)
        submission_id = submission.id
        session.commit()

        assert transition_submission(session, submission_id, "queued", "compiling")
        session.commit()
        assert transition_submission(session, submission_id, "compiling", "judging")
        session.commit()
        assert transition_submission(
            session,
            submission_id,
            "judging",
            "accepted",
            {"score": 100, "time_used_ms": 12, "memory_used_kb": 4096},
        )
        session.commit()

        saved = session.get(Submission, submission_id)
        assert saved is not None
        assert saved.status == "accepted"
        assert saved.score == 100
        assert saved.time_used_ms == 12
        assert saved.memory_used_kb == 4096
        assert saved.judged_at is not None
    engine.dispose()


def test_terminal_submission_cannot_be_reopened():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        submission = create_submission(session)
        submission_id = submission.id
        session.commit()

        assert transition_submission(session, submission_id, "queued", "system_error")
        session.commit()
        with pytest.raises(ValueError):
            transition_submission(session, submission_id, "system_error", "queued")
    engine.dispose()


def test_invalid_transition_and_unsafe_result_fields_are_rejected():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        submission = create_submission(session)
        with pytest.raises(ValueError):
            transition_submission(session, submission.id, "queued", "accepted")
        with pytest.raises(ValueError):
            transition_submission(
                session,
                submission.id,
                "queued",
                "compiling",
                {"source_code": "unexpected overwrite"},
            )
        with pytest.raises(ValueError):
            transition_submission(
                session,
                submission.id,
                "queued",
                "compiling",
                {"score": -1},
            )
    engine.dispose()


def test_missing_submission_returns_false():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        assert not transition_submission(
            session,
            uuid.uuid4(),
            "queued",
            "compiling",
        )
    engine.dispose()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("score", True),
        ("time_used_ms", False),
        ("memory_used_kb", True),
    ],
)
def test_boolean_values_are_not_accepted_as_integer_result_metrics(field, value):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as session:
            submission = create_submission(session)
            with pytest.raises(ValueError):
                transition_submission(
                    session,
                    submission.id,
                    "queued",
                    "compiling",
                    {field: value},
                )
    finally:
        engine.dispose()
