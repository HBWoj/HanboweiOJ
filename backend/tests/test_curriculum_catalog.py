from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.authorization import get_authenticated_user
from app.curriculum_catalog import (
    get_knowledge_point,
    get_knowledge_points,
    get_stages,
)
from app.main import app


def test_curriculum_catalog_has_three_ordered_stages():
    stages = get_stages()

    assert [stage["id"] for stage in stages] == ["beginner", "intermediate", "noi"]
    assert [stage["order"] for stage in stages] == [1, 2, 3]


def test_beginner_catalog_has_unique_ids_and_valid_difficulty():
    points = get_knowledge_points("beginner")
    ids = [point["id"] for point in points]

    assert len(points) >= 50
    assert len(ids) == len(set(ids))
    assert all(1 <= point["difficulty"] <= 5 for point in points)
    assert all(point["id"].startswith("beginner.") for point in points)


def test_catalog_returns_detached_objects():
    stages = get_stages()
    stages[0]["title"] = "changed"
    assert get_stages()[0]["title"] == "入门级"


def test_known_knowledge_point_can_be_retrieved():
    point = get_knowledge_point("beginner.cpp.arrays")

    assert point is not None
    assert point["title"] == "一维数组"
    assert point["difficulty"] == 1


def test_unknown_knowledge_point_returns_none():
    assert get_knowledge_point("beginner.not.real") is None


def test_curriculum_routes_require_a_session_and_filter_by_stage():
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="student")
    try:
        with TestClient(app) as client:
            stages_response = client.get("/api/v1/curriculum/stages")
            beginner_response = client.get("/api/v1/curriculum/knowledge-points?stage=beginner")
            invalid_stage_response = client.get("/api/v1/curriculum/knowledge-points?stage=unknown")

        assert stages_response.status_code == 200
        assert len(stages_response.json()["stages"]) == 3
        assert beginner_response.status_code == 200
        assert beginner_response.json()["items"]
        assert all(item["id"].startswith("beginner.") for item in beginner_response.json()["items"])
        assert invalid_stage_response.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_curriculum_route_returns_404_for_unknown_knowledge_point():
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="student")
    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/curriculum/knowledge-points/beginner.not.real")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()



def test_all_three_noi_stages_have_complete_bounded_knowledge_point_metadata():
    stages = {stage["id"]: stage for stage in get_stages()}
    all_points = get_knowledge_points()
    all_ids = [point["id"] for point in all_points]

    assert set(stages) == {"beginner", "intermediate", "noi"}
    assert len(all_ids) == len(set(all_ids))

    # Counts are a versioned baseline for the 2025 syllabus mapping.
    expected_counts = {"beginner": 73, "intermediate": 20, "noi": 18}
    for stage_id, stage in stages.items():
        points = get_knowledge_points(stage_id)
        assert len(points) == expected_counts[stage_id]
        page_start, page_end = stage["source_pages"]
        difficulty_min, difficulty_max = stage["difficulty_range"]

        assert points, f"{stage_id} must have mapped knowledge points"
        assert all(point["id"].startswith(f"{stage_id}.") for point in points)
        assert all(page_start <= point["source_page"] <= page_end for point in points)
        assert all(difficulty_min <= point["difficulty"] <= difficulty_max for point in points)
