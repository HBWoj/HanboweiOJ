"""Deterministic scoring helpers for OI and ACM/ICPC-style contests.

These pure functions do not access the database or execute submitted programs. They
consume finalized judge outcomes and can be called by a transactional score updater.
"""

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class ScoringSubmission:
    """A finalized contest attempt, with elapsed seconds from contest start."""

    user_id: str
    problem_id: str
    elapsed_seconds: int
    score: int
    accepted: bool

    def __post_init__(self) -> None:
        if not self.user_id or not self.problem_id:
            raise ValueError("user_id and problem_id are required")
        if self.elapsed_seconds < 0:
            raise ValueError("elapsed_seconds cannot be negative")
        if self.score < 0:
            raise ValueError("score cannot be negative")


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
        if not problem_id or maximum <= 0:
            raise ValueError("every problem needs a positive maximum score")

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
    if penalty_minutes < 0:
        raise ValueError("penalty_minutes cannot be negative")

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
        attempts.sort(key=lambda item: item.elapsed_seconds)
        wrong_before_acceptance = 0
        for attempt in attempts:
            if attempt.accepted:
                solved_by_user[user_id] += 1
                penalty_by_user[user_id] += (
                    attempt.elapsed_seconds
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
