import shutil
import subprocess

LESSON_ID = "noi.cpp.oop.lesson-01"


def test_noi_oop_lesson_matches_syllabus_and_is_published():
    from app.curriculum_catalog import get_knowledge_point
    from app.lesson_content import get_lesson

    lesson = get_lesson(LESSON_ID)
    point = get_knowledge_point("noi.cpp.oop")
    assert lesson is not None
    assert point is not None
    assert lesson["stage"] == "noi"
    assert lesson["knowledge_point_id"] == point["id"]
    assert lesson["source"]["syllabus"] == "CCF-NOI-2025"
    assert lesson["source"]["printed_pages"] == [26]
    assert point["source_page"] == 26
    assert lesson["difficulty"] == point["difficulty"] == 8
    assert lesson["status"] == "published"
    assert len(lesson["objectives"]) >= 8
    assert len(lesson["classroom_exercises"]) >= 3
    assert len(lesson["sections"]) == 8
    assert len(lesson["common_mistakes"]) >= 10
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) >= 12
    assert lesson["luogu_problems"] == []


def test_noi_oop_examples_compile_and_match_samples_with_cpp17(tmp_path):
    from app.lesson_content import get_lesson

    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")
    lesson = get_lesson(LESSON_ID)
    assert lesson is not None
    compiled_count = 0
    for index, section in enumerate(lesson["sections"]):
        source = section.get("code")
        if not source:
            continue
        compiled_count += 1
        source_path = tmp_path / f"noi_oop_section_{index}.cpp"
        binary_path = tmp_path / f"noi_oop_section_{index}"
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
    assert compiled_count == 3
