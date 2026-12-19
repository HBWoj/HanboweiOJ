import shutil
import subprocess

LESSON_ID = "intermediate.cpp.stl_iterators.lesson-01"


def test_intermediate_iterator_lesson_is_published_and_matches_syllabus():
    from app.curriculum_catalog import get_knowledge_point
    from app.lesson_content import get_lesson

    lesson = get_lesson(LESSON_ID)
    point = get_knowledge_point("intermediate.cpp.stl_iterators")

    assert lesson is not None
    assert point is not None
    assert lesson["stage"] == "intermediate"
    assert lesson["knowledge_point_id"] == point["id"]
    assert lesson["source"]["syllabus"] == "CCF-NOI-2025"
    assert lesson["source"]["printed_pages"] == [19]
    assert point["source_page"] == 19
    assert lesson["difficulty"] == point["difficulty"] == 5
    assert lesson["status"] == "published"
    assert len(lesson["objectives"]) >= 6
    assert len(lesson["classroom_exercises"]) >= 3
    assert len(lesson["sections"]) == 7
    assert len(lesson["common_mistakes"]) >= 6
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) >= 6


def test_intermediate_lesson_appears_only_in_its_stage_listing():
    from app.lesson_content import list_lessons

    beginner_ids = {item["id"] for item in list_lessons("beginner")}
    intermediate_ids = {item["id"] for item in list_lessons("intermediate")}
    noi_ids = {item["id"] for item in list_lessons("noi")}

    assert LESSON_ID not in beginner_ids
    assert LESSON_ID in intermediate_ids
    assert LESSON_ID not in noi_ids


def test_intermediate_iterator_lesson_code_examples_compile_with_cpp17(tmp_path):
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
        source_path = tmp_path / f"iterator_section_{index}.cpp"
        binary_path = tmp_path / f"iterator_section_{index}"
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


def test_intermediate_iterator_integrated_example_matches_sample(tmp_path):
    from app.lesson_content import get_lesson

    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    lesson = get_lesson(LESSON_ID)
    assert lesson is not None
    section = lesson["sections"][6]
    source_path = tmp_path / "iterator_count.cpp"
    binary_path = tmp_path / "iterator_count"
    source_path.write_text(section["code"], encoding="utf-8")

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
    assert compiled.returncode == 0, compiled.stderr

    result = subprocess.run(
        [str(binary_path)],
        input=section["input"],
        capture_output=True,
        check=False,
        text=True,
        timeout=3,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == section["output"] + "\n"


def test_intermediate_iterator_lesson_navigation_is_stage_local():
    from app.lesson_content import get_lesson

    lesson = get_lesson(LESSON_ID)

    assert lesson is not None
    assert lesson["previous_lesson_id"] is None
    assert lesson["next_lesson_id"] == "intermediate.cpp.stl_associative.lesson-01"
