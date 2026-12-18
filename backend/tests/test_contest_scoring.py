import pytest

from app.contest_scoring import (
    ScoringSubmission,
    calculate_acm_standings,
    calculate_custom_standings,
    calculate_oi_standings,
)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"score": True},
        {"score": 1.5},
        {"accepted": 1},
        {"penalty_eligible": 0},
    ],
)
def test_scoring_submission_rejects_invalid_score_and_boolean_flags(kwargs):
    values = {
        "user_id": "alice",
        "problem_id": "A",
        "elapsed_seconds": 10,
        "score": 0,
        "accepted": False,
        "penalty_eligible": True,
    }
    values.update(kwargs)
    with pytest.raises(ValueError):
        ScoringSubmission(**values)


@pytest.mark.parametrize("maximum", [True, 1.5, 0, -1])
def test_oi_rejects_non_positive_or_non_integer_problem_maximum(maximum):
    with pytest.raises(ValueError):
        calculate_oi_standings([], {"A": maximum})


@pytest.mark.parametrize("penalty", [True, 1.5, -1])
def test_acm_rejects_non_integer_or_negative_penalty_minutes(penalty):
    with pytest.raises(ValueError):
        calculate_acm_standings([], {"A"}, penalty_minutes=penalty)


def test_oi_uses_best_attempt_per_problem_and_sums_partial_scores():
    attempts = [
        ScoringSubmission("alice", "A", 10, 40, False),
        ScoringSubmission("alice", "A", 20, 75, False),
        ScoringSubmission("alice", "B", 30, 100, True),
        ScoringSubmission("bob", "A", 15, 75, False),
        ScoringSubmission("bob", "B", 35, 80, False),
    ]

    standings = calculate_oi_standings(attempts, {"A": 100, "B": 100})

    assert [(row.user_id, row.rank, row.total_score) for row in standings] == [
        ("alice", 1, 175),
        ("bob", 2, 155),
    ]
    assert standings[0].solved_count == 1
    assert standings[0].penalty_seconds == 0


def test_oi_equal_scores_share_competition_rank_and_include_no_submission_participants():
    attempts = [ScoringSubmission("alice", "A", 10, 50, False)]
    standings = calculate_oi_standings(
        attempts,
        {"A": 100},
        participant_ids={"alice", "bob", "carol"},
    )

    assert [(row.user_id, row.rank, row.total_score) for row in standings] == [
        ("alice", 1, 50),
        ("bob", 2, 0),
        ("carol", 2, 0),
    ]


def test_oi_caps_scores_to_problem_maximum():
    attempts = [ScoringSubmission("alice", "A", 10, 150, True)]
    standings = calculate_oi_standings(attempts, {"A": 100})
    assert standings[0].total_score == 100
    assert standings[0].solved_count == 1


def test_oi_rejects_invalid_maximum_score():
    with pytest.raises(ValueError):
        calculate_oi_standings([], {"A": 0})


def test_acm_ranks_by_solved_then_penalty_and_ignores_attempts_after_acceptance():
    attempts = [
        ScoringSubmission("alice", "A", 300, 0, False),
        ScoringSubmission("alice", "A", 600, 100, True),
        ScoringSubmission("alice", "A", 700, 0, False),
        ScoringSubmission("alice", "B", 900, 100, True),
        ScoringSubmission("bob", "A", 500, 100, True),
        ScoringSubmission("bob", "B", 1000, 100, True),
    ]

    standings = calculate_acm_standings(attempts, {"A", "B"}, penalty_minutes=20)

    assert [(row.user_id, row.solved_count, row.penalty_seconds) for row in standings] == [
        ("bob", 2, 1500),
        ("alice", 2, 2700),
    ]


def test_acm_wrong_attempts_without_acceptance_do_not_add_penalty():
    attempts = [
        ScoringSubmission("alice", "A", 60, 0, False),
        ScoringSubmission("alice", "A", 120, 0, False),
    ]
    standings = calculate_acm_standings(
        attempts,
        {"A"},
        participant_ids={"alice", "bob"},
    )
    assert [(row.user_id, row.rank, row.penalty_seconds) for row in standings] == [
        ("alice", 1, 0),
        ("bob", 1, 0),
    ]


def test_acm_equal_results_share_rank():
    attempts = [
        ScoringSubmission("alice", "A", 120, 100, True),
        ScoringSubmission("bob", "A", 120, 100, True),
        ScoringSubmission("carol", "A", 180, 100, True),
    ]
    standings = calculate_acm_standings(attempts, {"A"})
    assert [(row.user_id, row.rank) for row in standings] == [
        ("alice", 1),
        ("bob", 1),
        ("carol", 3),
    ]


def test_acm_rejects_negative_penalty():
    with pytest.raises(ValueError):
        calculate_acm_standings([], {"A"}, penalty_minutes=-1)


def test_scoring_submission_rejects_negative_values():
    with pytest.raises(ValueError):
        ScoringSubmission("alice", "A", -1, 0, False)
    with pytest.raises(ValueError):
        ScoringSubmission("alice", "A", 1, -1, False)


def test_custom_ranking_can_prioritize_penalty_before_total_score():
    attempts = [
        ScoringSubmission("alice", "A", 5000, 100, True),
        ScoringSubmission("alice", "B", 5100, 50, False),
        ScoringSubmission("bob", "A", 100, 100, True),
        ScoringSubmission("bob", "B", 200, 100, True),
    ]
    standings = calculate_custom_standings(
        attempts,
        {"A": 100, "B": 100},
        rank_by=["penalty_seconds", "total_score"],
    )
    assert [row.user_id for row in standings] == ["bob", "alice"]


def test_custom_ranking_shares_rank_when_configured_fields_match():
    attempts = [
        ScoringSubmission("alice", "A", 120, 100, True),
        ScoringSubmission("bob", "A", 120, 100, True),
    ]
    standings = calculate_custom_standings(
        attempts,
        {"A": 100},
        rank_by=["total_score", "penalty_seconds"],
    )
    assert [(row.user_id, row.rank) for row in standings] == [
        ("alice", 1),
        ("bob", 1),
    ]


def test_custom_ranking_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        calculate_custom_standings([], {"A": 100}, rank_by=[])
    with pytest.raises(ValueError):
        calculate_custom_standings(
            [],
            {"A": 100},
            rank_by=["total_score", "total_score"],
        )
    with pytest.raises(ValueError):
        calculate_custom_standings([], {"A": 100}, rank_by=["unknown"])


def test_acm_attempt_order_within_same_second_counts_wrong_before_acceptance():
    attempts = [
        ScoringSubmission("alice", "A", 100.1, 0, False),
        ScoringSubmission("alice", "A", 100.9, 100, True),
    ]
    standings = calculate_acm_standings(attempts, {"A"}, penalty_minutes=20)
    assert standings[0].penalty_seconds == 1300


def test_acm_wrong_attempt_after_acceptance_in_same_second_adds_no_penalty():
    attempts = [
        ScoringSubmission("alice", "A", 100.1, 100, True),
        ScoringSubmission("alice", "A", 100.9, 0, False),
    ]
    standings = calculate_acm_standings(attempts, {"A"}, penalty_minutes=20)
    assert standings[0].penalty_seconds == 100


@pytest.mark.parametrize("elapsed", [float("nan"), float("inf"), -float("inf"), True])
def test_scoring_submission_rejects_non_finite_or_boolean_elapsed_time(elapsed):
    with pytest.raises(ValueError):
        ScoringSubmission("alice", "A", elapsed, 0, False)


def test_acm_compile_or_system_error_does_not_add_wrong_attempt_penalty():
    attempts = [
        ScoringSubmission("alice", "A", 60, 0, False, penalty_eligible=False),
        ScoringSubmission("alice", "A", 120, 100, True),
    ]
    standings = calculate_acm_standings(attempts, {"A"}, penalty_minutes=20)
    assert standings[0].penalty_seconds == 120


def test_custom_ranking_uses_contest_configured_penalty_minutes():
    attempts = [
        ScoringSubmission("alice", "A", 60, 0, False),
        ScoringSubmission("alice", "A", 120, 100, True),
    ]

    standings = calculate_custom_standings(
        attempts,
        {"A": 100},
        rank_by=["penalty_seconds"],
        penalty_minutes=5,
    )

    assert standings[0].penalty_seconds == 420


@pytest.mark.parametrize("penalty", [True, 1.5, -1])
def test_custom_ranking_rejects_invalid_penalty_minutes(penalty):
    with pytest.raises(ValueError):
        calculate_custom_standings(
            [],
            {"A": 100},
            rank_by=["total_score"],
            penalty_minutes=penalty,
        )
