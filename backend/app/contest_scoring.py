"""Deterministic scoring helpers for OI and ACM/ICPC-style contests.

These pure functions do not access the database or execute submitted programs. They
consume finalized judge outcomes and can be called by a transactional score updater.
"""

import math
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ScoringSubmission:
    """A finalized contest attempt, with elapsed seconds from contest start."""

    user_id: str
    problem_id: str
    elapsed_seconds: float
    score: int
    accepted: bool
    penalty_eligible: bool = True

    def __post_init__(self) -> None:
        if not self.user_id or not self.problem_id:
            raise ValueError("user_id and problem_id are required")
        if (
            isinstance(self.elapsed_seconds, bool)
            or not isinstance(self.elapsed_seconds, (int, float))
            or not math.isfinite(self.elapsed_seconds)
            or self.elapsed_seconds < 0
        ):
            raise ValueError("elapsed_seconds must be a finite non-negative number")
        if type(self.score) is not int or self.score < 0:
            raise ValueError("score must be a non-negative integer")
        if type(self.accepted) is not bool or type(self.penalty_eligible) is not bool:
            raise ValueError("accepted and penalty_eligible must be booleans")


@dataclass(frozen=True, slots=True)
class ContestStanding:
    """One contestant's calculated aggregate result."""

    user_id: str
    rank: int
    total_score: int
    solved_count: int
    penalty_seconds: int


def calculate_oi_standings(
    submissions: Iterable[ScoringSubmission],
    problem_max_scores: dict[str, int],
    participant_ids: set[str] | None = None,
) -> list[ContestStanding]:
    """Sum each contestant's best score per problem; equal scores share a rank."""
    for problem_id, maximum in problem_max_scores.items():
        if (
            not isinstance(problem_id, str)
            or not problem_id
            or type(maximum) is not int
            or maximum <= 0
        ):
            raise ValueError("every problem needs a positive integer maximum score")

    best: dict[tuple[str, str], int] = {}
    contestants: set[str] = set(participant_ids or ())
    for attempt in submissions:
        if attempt.problem_id not in problem_max_scores:
            continue
        contestants.add(attempt.user_id)
        key = (attempt.user_id, attempt.problem_id)
        capped_score = min(attempt.score, problem_max_scores[attempt.problem_id])
        best[key] = max(best.get(key, 0), capped_score)

    totals: dict[str, int] = defaultdict(int)
    for (user_id, _problem_id), score in best.items():
        totals[user_id] += score

    ordered = sorted(contestants, key=lambda user_id: (-totals[user_id], user_id))
    standings: list[ContestStanding] = []
    previous_score: int | None = None
    current_rank = 0
    for index, user_id in enumerate(ordered, start=1):
        score = totals[user_id]
        if score != previous_score:
            current_rank = index
        solved = sum(
            1
            for problem_id in problem_max_scores
            if best.get((user_id, problem_id), 0) == problem_max_scores[problem_id]
        )
        standings.append(
            ContestStanding(
                user_id=user_id,
                rank=current_rank,
                total_score=score,
                solved_count=solved,
                penalty_seconds=0,
            )
        )
        previous_score = score
    return standings


def calculate_acm_standings(
    submissions: Iterable[ScoringSubmission],
    problem_ids: set[str],
    penalty_minutes: int = 20,
    participant_ids: set[str] | None = None,
) -> list[ContestStanding]:
    """Rank by solved count, then accepted-time plus pre-AC wrong-attempt penalties."""
    if type(penalty_minutes) is not int or penalty_minutes < 0:
        raise ValueError("penalty_minutes must be a non-negative integer")

    attempts_by_user_problem: dict[tuple[str, str], list[ScoringSubmission]] = defaultdict(list)
    contestants: set[str] = set(participant_ids or ())
    for attempt in submissions:
        if attempt.problem_id not in problem_ids:
            continue
        contestants.add(attempt.user_id)
        attempts_by_user_problem[(attempt.user_id, attempt.problem_id)].append(attempt)

    solved_by_user: dict[str, int] = defaultdict(int)
    penalty_by_user: dict[str, int] = defaultdict(int)
    penalty_seconds_per_wrong = penalty_minutes * 60

    for (user_id, _problem_id), attempts in attempts_by_user_problem.items():
        attempts.sort(key=lambda item: (item.elapsed_seconds, not item.accepted))
        wrong_before_acceptance = 0
        for attempt in attempts:
            if not attempt.penalty_eligible:
                continue
            if attempt.accepted:
                solved_by_user[user_id] += 1
                penalty_by_user[user_id] += (
                    int(attempt.elapsed_seconds)
                    + wrong_before_acceptance * penalty_seconds_per_wrong
                )
                break
            wrong_before_acceptance += 1

    ordered = sorted(
        contestants,
        key=lambda user_id: (
            -solved_by_user[user_id],
            penalty_by_user[user_id],
            user_id,
        ),
    )
    standings: list[ContestStanding] = []
    previous_key: tuple[int, int] | None = None
    current_rank = 0
    for index, user_id in enumerate(ordered, start=1):
        rank_key = (solved_by_user[user_id], penalty_by_user[user_id])
        if rank_key != previous_key:
            current_rank = index
        standings.append(
            ContestStanding(
                user_id=user_id,
                rank=current_rank,
                total_score=solved_by_user[user_id],
                solved_count=solved_by_user[user_id],
                penalty_seconds=penalty_by_user[user_id],
            )
        )
        previous_key = rank_key
    return standings


_CUSTOM_RANK_FIELDS = frozenset({"total_score", "solved_count", "penalty_seconds"})


def calculate_custom_standings(
    submissions: Iterable[ScoringSubmission],
    problem_max_scores: dict[str, int],
    rank_by: list[str],
    participant_ids: set[str] | None = None,
    penalty_minutes: int = 20,
) -> list[ContestStanding]:
    """Apply a validated configurable ranking order to score, solves and penalty.

    total_score and solved_count sort descending; penalty_seconds sorts ascending.
    The rank is shared when all configured ranking fields are equal.
    """
    if not rank_by or len(rank_by) > len(_CUSTOM_RANK_FIELDS):
        raise ValueError("rank_by must contain one to three ranking fields")
    if not all(isinstance(field, str) for field in rank_by):
        raise ValueError("rank_by fields must be strings")
    if len(set(rank_by)) != len(rank_by) or set(rank_by) - _CUSTOM_RANK_FIELDS:
        raise ValueError("rank_by contains duplicate or unsupported fields")

    if type(penalty_minutes) is not int or penalty_minutes < 0:
        raise ValueError("penalty_minutes must be a non-negative integer")

    attempts = list(submissions)
    oi_rows = calculate_oi_standings(
        attempts,
        problem_max_scores,
        participant_ids=participant_ids,
    )
    acm_rows = calculate_acm_standings(
        attempts,
        set(problem_max_scores),
        penalty_minutes=penalty_minutes,
        participant_ids=participant_ids,
    )
    acm_by_user = {row.user_id: row for row in acm_rows}

    metrics = {
        row.user_id: {
            "total_score": row.total_score,
            "solved_count": row.solved_count,
            "penalty_seconds": acm_by_user[row.user_id].penalty_seconds,
        }
        for row in oi_rows
    }

    def sort_key(user_id: str) -> tuple:
        values = metrics[user_id]
        return tuple(
            values[field] if field == "penalty_seconds" else -values[field] for field in rank_by
        ) + (user_id,)

    ordered = sorted(metrics, key=sort_key)
    standings: list[ContestStanding] = []
    previous_rank_key: tuple | None = None
    current_rank = 0
    for index, user_id in enumerate(ordered, start=1):
        rank_key = tuple(metrics[user_id][field] for field in rank_by)
        if rank_key != previous_rank_key:
            current_rank = index
        standings.append(
            ContestStanding(
                user_id=user_id,
                rank=current_rank,
                total_score=metrics[user_id]["total_score"],
                solved_count=metrics[user_id]["solved_count"],
                penalty_seconds=metrics[user_id]["penalty_seconds"],
            )
        )
        previous_rank_key = rank_key
    return standings


# Bump only when persisted scoring semantics change. Keep every historical
# version supported while contests still reference it; add version-specific
# dispatch rather than replacing an older implementation in place.
CURRENT_CONTEST_SCORING_VERSION = "1"
SUPPORTED_CONTEST_SCORING_VERSIONS = frozenset({"1"})
