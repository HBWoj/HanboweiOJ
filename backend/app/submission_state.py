"""Compare-and-set submission state transitions for queue workers."""

import uuid
from collections.abc import Mapping
from typing import Any

from sqlalchemy import func, update
from sqlalchemy.orm import Session

from app.domain_models import Submission, SubmissionStatus


_ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    SubmissionStatus.QUEUED.value: frozenset(
        {SubmissionStatus.COMPILING.value, SubmissionStatus.SYSTEM_ERROR.value}
    ),
    SubmissionStatus.COMPILING.value: frozenset(
        {
            SubmissionStatus.JUDGING.value,
            SubmissionStatus.COMPILE_ERROR.value,
            SubmissionStatus.SYSTEM_ERROR.value,
        }
    ),
    SubmissionStatus.JUDGING.value: frozenset(
        {
            SubmissionStatus.ACCEPTED.value,
            SubmissionStatus.WRONG_ANSWER.value,
            SubmissionStatus.TIME_LIMIT_EXCEEDED.value,
            SubmissionStatus.MEMORY_LIMIT_EXCEEDED.value,
            SubmissionStatus.RUNTIME_ERROR.value,
            SubmissionStatus.SYSTEM_ERROR.value,
        }
    ),
}

_RESULT_FIELDS = frozenset(
    {"score", "time_used_ms", "memory_used_kb", "public_message"}
)


def transition_submission(
    session: Session,
    submission_id: uuid.UUID,
    expected_status: str,
    new_status: str,
    result_fields: Mapping[str, Any] | None = None,
) -> bool:
    """Atomically transition only when the stored state matches expected_status.

    The caller owns the transaction and must commit or roll it back. Returning False
    means another worker already changed the row or the expected state was stale.
    Terminal submissions cannot be reopened; a retry must create a new submission.
    """
    allowed = _ALLOWED_TRANSITIONS.get(expected_status)
    if allowed is None or new_status not in allowed:
        raise ValueError(f"invalid submission transition: {expected_status} -> {new_status}")

    values: dict[str, Any] = {"status": new_status}
    supplied = dict(result_fields or {})
    unknown = set(supplied) - _RESULT_FIELDS
    if unknown:
        raise ValueError(f"unsupported submission result fields: {', '.join(sorted(unknown))}")
    if "score" in supplied and (not isinstance(supplied["score"], int) or supplied["score"] < 0):
        raise ValueError("score must be a non-negative integer")
    for field in ("time_used_ms", "memory_used_kb"):
        value = supplied.get(field)
        if value is not None and (not isinstance(value, int) or value < 0):
            raise ValueError(f"{field} must be a non-negative integer")
    if "public_message" in supplied:
        message = supplied["public_message"]
        if message is not None and (not isinstance(message, str) or len(message) > 5000):
            raise ValueError("public_message must be a string of at most 5000 characters")
    values.update(supplied)

    terminal = new_status not in {
        SubmissionStatus.COMPILING.value,
        SubmissionStatus.JUDGING.value,
    }
    if terminal:
        values["judged_at"] = func.now()

    result = session.execute(
        update(Submission)
        .where(
            Submission.id == submission_id,
            Submission.status == expected_status,
        )
        .values(**values)
        .execution_options(synchronize_session=False)
    )
    return result.rowcount == 1
