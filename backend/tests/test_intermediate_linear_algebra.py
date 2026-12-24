import shutil
import subprocess

LESSON_ID = "intermediate.math.linear_algebra.lesson-01"


def test_linear_algebra_lesson_matches_syllabus_and_is_published():
    from app.curriculum_catalog import get_knowledge_point
    from app.lesson_content import get_lesson

    lesson = get_lesson(LESSON_ID)
    point = get_knowledge_point("intermediate.math.linear_algebra")

    assert lesson is not None
    assert point is not None
    assert lesson["stage"] == "intermediate"
    assert lesson["knowledge_point_id"] == point["id"]
    assert lesson["source"]["syllabus"] == "CCF-NOI-2025"
    assert lesson["source"]["printed_pages"] == [24]
    assert point["source_page"] == 24
    assert lesson["difficulty"] == point["difficulty"] == 6
    assert lesson["status"] == "published"
    assert len(lesson["objectives"]) >= 8
    assert len(lesson["classroom_exercises"]) >= 3
    assert len(lesson["sections"]) == 8
    assert len(lesson["common_mistakes"]) >= 8
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) >= 8
    assert lesson["luogu_problems"] == []


def test_linear_algebra_lesson_is_listed_only_in_intermediate_stage():
    from app.lesson_content import list_lessons

    beginner_ids = {item["id"] for item in list_lessons("beginner")}
    intermediate_ids = {item["id"] for item in list_lessons("intermediate")}
    noi_ids = {item["id"] for item in list_lessons("noi")}

    assert LESSON_ID not in beginner_ids
    assert LESSON_ID in intermediate_ids
    assert LESSON_ID not in noi_ids


def test_linear_algebra_examples_compile_and_match_samples_with_cpp17(tmp_path):
    from app.lesson_content import get_lesson

    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    lesson = get_lesson(LESSON_ID)
    assert lesson is not None

    for index, section in enumerate(lesson["sections"]):
        source = section.get("code")
        if not source:
            continue
        source_path = tmp_path / f"linear_algebra_section_{index}.cpp"
        binary_path = tmp_path / f"linear_algebra_section_{index}"
        source_path.write_text(source, encoding="utf-8")
        compiled = subprocess.run(
            [
                compiler,
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-pedantic",
                str(source_path),
                "-o",
                str(binary_path),
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=30,
        )
        assert compiled.returncode == 0, (
            f"Section {index + 1} failed to compile:\n{compiled.stderr}"
        )
        result = subprocess.run(
            [str(binary_path)],
            input=section.get("input", ""),
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == section["output"].strip()

        if index == 0:
            extra = subprocess.run(
                [str(binary_path)],
                input="1\n-2\n3",
                capture_output=True,
                check=False,
                text=True,
                timeout=5,
            )
            assert extra.returncode == 0, extra.stderr
            assert extra.stdout.strip() == "1\n-6"

        if index == 2:
            extra = subprocess.run(
                [str(binary_path)],
                input="1 1 1\n-2\n3",
                capture_output=True,
                check=False,
                text=True,
                timeout=5,
            )
            assert extra.returncode == 0, extra.stderr
            assert extra.stdout.strip() == "-6"

        if index == 4:
            edge_cases = [
                ("0", "0"),
                ("1", "1"),
                ("50", "586268941"),
            ]
            for extra_input, expected in edge_cases:
                extra = subprocess.run(
                    [str(binary_path)],
                    input=extra_input,
                    capture_output=True,
                    check=False,
                    text=True,
                    timeout=5,
                )
                assert extra.returncode == 0, extra.stderr
                assert extra.stdout.strip() == expected


def test_linear_algebra_navigation_follows_dp_optimization_lesson():
    from app.lesson_content import get_lesson

    lesson = get_lesson(LESSON_ID)

    assert lesson is not None
    assert (
        lesson["previous_lesson_id"]
        == "intermediate.algorithm.dp_optimization.lesson-01"
    )
