"""Compile and verify complete C++ examples embedded in published lessons."""

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from app.lesson_content import LESSONS


def test_published_cpp_examples_compile_and_match_documented_samples():
    """Every complete C++ program shown in a lesson must compile as GNU++17."""
    compiler = shutil.which("g++")
    if compiler is None:
        pytest.skip("g++ is required to validate published GNU++17 examples")

    checked_programs = 0
    checked_samples = 0

    with tempfile.TemporaryDirectory(prefix="hanbowei-lesson-examples-") as temp_dir:
        work_dir = Path(temp_dir)

        for lesson in LESSONS:
            if lesson.get("status") != "published":
                continue

            for section_index, section in enumerate(lesson.get("sections", [])):
                code = section.get("code")
                if not isinstance(code, str) or not re.search(r"\bmain\s*\(", code):
                    continue

                checked_programs += 1
                label = f"{lesson['id']} / {section.get('heading', section_index + 1)}"
                source_path = work_dir / f"example_{checked_programs}.cpp"
                executable_path = work_dir / f"example_{checked_programs}"
                source_path.write_text(code, encoding="utf-8")

                compiled = subprocess.run(
                    [
                        compiler,
                        "-std=c++17",
                        "-O2",
                        "-pipe",
                        str(source_path),
                        "-o",
                        str(executable_path),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                    timeout=30,
                )
                assert compiled.returncode == 0, (
                    f"GNU++17 compilation failed for {label}:\n"
                    f"{compiled.stdout}\n{compiled.stderr}"
                )

                if not section.get("runtime_check", True):
                    continue
                if "input" not in section or "output" not in section:
                    continue

                sample_input = section["input"]
                needs_input = any(
                    token in code for token in ("cin", "scanf", "getchar", "getline")
                )
                if needs_input and not sample_input:
                    continue

                checked_samples += 1
                runtime_dir = work_dir / f"runtime_{checked_programs}"
                runtime_dir.mkdir()
                try:
                    executed = subprocess.run(
                        [str(executable_path)],
                        input=sample_input,
                        cwd=runtime_dir,
                        capture_output=True,
                        text=True,
                        check=False,
                        timeout=2,
                    )
                except subprocess.TimeoutExpired as exc:
                    pytest.fail(f"Sample execution timed out for {label}: {exc}")

                assert executed.returncode == 0, (
                    f"Sample execution failed for {label}:\n{executed.stderr}"
                )
                expected = section["output"].replace("\r\n", "\n").rstrip("\n")
                actual = executed.stdout.replace("\r\n", "\n").rstrip("\n")
                assert actual == expected, (
                    f"Documented sample output mismatch for {label}:\n"
                    f"expected: {expected!r}\n"
                    f"actual:   {actual!r}"
                )

    assert checked_programs > 0, "No complete C++ lesson examples were found"
    assert checked_samples > 0, "No runnable lesson samples were checked"
