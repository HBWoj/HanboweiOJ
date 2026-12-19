import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.authorization import get_authenticated_user
from app.curriculum_catalog import get_knowledge_point
from app.lesson_content import get_lesson, list_lessons
from app.main import app


def test_published_lesson_is_listed_by_stage():
    lessons = list_lessons("beginner")

    assert len(lessons) == 74
    assert lessons[0]["id"] == "beginner.computer.architecture.lesson-01"
    assert lessons[0]["knowledge_point_id"] == "beginner.computer.architecture"
    assert lessons[1]["id"] == "beginner.computer.operating_systems.lesson-01"
    assert lessons[1]["knowledge_point_id"] == "beginner.computer.operating_systems"
    assert lessons[2]["id"] == "beginner.computer.networks.lesson-01"
    assert lessons[2]["knowledge_point_id"] == "beginner.computer.networks"
    assert lessons[3]["id"] == "beginner.computer.history.lesson-01"
    assert lessons[3]["knowledge_point_id"] == "beginner.computer.history"
    assert lessons[4]["id"] == "beginner.noi.history.lesson-01"
    assert lessons[4]["knowledge_point_id"] == "beginner.noi.history"
    assert lessons[5]["id"] == "beginner.computer.bits_bytes.lesson-01"
    assert lessons[5]["knowledge_point_id"] == "beginner.computer.bits_bytes"
    assert lessons[6]["id"] == "beginner.cpp.toolchain.lesson-01"
    assert lessons[6]["knowledge_point_id"] == "beginner.cpp.toolchain"
    assert lessons[7]["id"] == "beginner.computer.files.lesson-01"
    assert lessons[7]["knowledge_point_id"] == "beginner.computer.files"
    assert lessons[8]["id"] == "beginner.cpp.ide.lesson-01"
    assert lessons[8]["knowledge_point_id"] == "beginner.cpp.ide"
    assert lessons[9]["id"] == "beginner.cpp.gpp.lesson-01"
    assert lessons[9]["knowledge_point_id"] == "beginner.cpp.gpp"
    assert lessons[10]["id"] == "beginner.cpp.input_output.lesson-01"
    assert lessons[10]["knowledge_point_id"] == "beginner.cpp.input_output"
    assert lessons[11]["id"] == "beginner.cpp.identifiers.lesson-01"
    assert lessons[11]["knowledge_point_id"] == "beginner.cpp.identifiers"
    assert lessons[12]["id"] == "beginner.cpp.constants_variables.lesson-01"
    assert lessons[12]["knowledge_point_id"] == "beginner.cpp.constants_variables"
    assert lessons[13]["id"] == "beginner.cpp.basic_types.lesson-01"
    assert lessons[13]["knowledge_point_id"] == "beginner.cpp.basic_types"
    assert lessons[14]["id"] == "beginner.cpp.headers_namespaces.lesson-01"
    assert lessons[14]["knowledge_point_id"] == "beginner.cpp.headers_namespaces"
    assert lessons[15]["id"] == "beginner.cpp.build_debug.lesson-01"
    assert lessons[15]["knowledge_point_id"] == "beginner.cpp.build_debug"
    assert lessons[16]["id"] == "beginner.cpp.operators.lesson-01"
    assert lessons[16]["knowledge_point_id"] == "beginner.cpp.operators"
    assert lessons[17]["id"] == "beginner.cpp.increment.lesson-01"
    assert lessons[17]["knowledge_point_id"] == "beginner.cpp.increment"
    assert lessons[18]["id"] == "beginner.cpp.conditional.lesson-01"
    assert lessons[18]["knowledge_point_id"] == "beginner.cpp.conditional"
    assert lessons[19]["id"] == "beginner.cpp.bitwise.lesson-01"
    assert lessons[19]["knowledge_point_id"] == "beginner.cpp.bitwise"
    assert lessons[20]["id"] == "beginner.cpp.math_functions.lesson-01"
    assert lessons[20]["knowledge_point_id"] == "beginner.cpp.math_functions"
    assert lessons[21]["id"] == "beginner.cpp.branches.lesson-01"
    assert lessons[21]["knowledge_point_id"] == "beginner.cpp.branches"
    assert lessons[22]["id"] == "beginner.cpp.loops.lesson-01"
    assert lessons[22]["knowledge_point_id"] == "beginner.cpp.loops"
    assert lessons[23]["id"] == "beginner.cpp.nested_loops.lesson-01"
    assert lessons[23]["knowledge_point_id"] == "beginner.cpp.nested_loops"
    assert lessons[24]["id"] == "beginner.cpp.program_design.lesson-01"
    assert lessons[24]["knowledge_point_id"] == "beginner.cpp.program_design"
    assert lessons[25]["id"] == "beginner.cpp.flowcharts.lesson-01"
    assert lessons[25]["knowledge_point_id"] == "beginner.cpp.flowcharts"
    assert lessons[26]["id"] == "beginner.cpp.arrays.lesson-01"
    assert lessons[26]["knowledge_point_id"] == "beginner.cpp.arrays"
    assert lessons[27]["id"] == "beginner.cpp.multidimensional_arrays.lesson-01"
    assert lessons[27]["knowledge_point_id"] == "beginner.cpp.multidimensional_arrays"
    assert lessons[28]["id"] == "beginner.cpp.char_arrays.lesson-01"
    assert lessons[28]["knowledge_point_id"] == "beginner.cpp.char_arrays"
    assert lessons[29]["id"] == "beginner.cpp.string.lesson-01"
    assert lessons[29]["knowledge_point_id"] == "beginner.cpp.string"
    assert lessons[30]["id"] == "beginner.cpp.functions.lesson-01"
    assert lessons[30]["knowledge_point_id"] == "beginner.cpp.functions"
    assert lessons[31]["id"] == "beginner.cpp.parameters.lesson-01"
    assert lessons[31]["knowledge_point_id"] == "beginner.cpp.parameters"
    assert lessons[32]["id"] == "beginner.cpp.scope.lesson-01"
    assert lessons[32]["knowledge_point_id"] == "beginner.cpp.scope"
    assert lessons[33]["id"] == "beginner.cpp.recursion.lesson-01"
    assert lessons[33]["knowledge_point_id"] == "beginner.cpp.recursion"
    assert lessons[34]["id"] == "beginner.cpp.struct.lesson-01"
    assert lessons[34]["knowledge_point_id"] == "beginner.cpp.struct"
    assert lessons[35]["id"] == "beginner.cpp.union.lesson-01"
    assert lessons[35]["knowledge_point_id"] == "beginner.cpp.union"
    assert lessons[36]["id"] == "beginner.cpp.pointers.lesson-01"
    assert lessons[36]["knowledge_point_id"] == "beginner.cpp.pointers"
    assert lessons[37]["id"] == "beginner.cpp.references.lesson-01"
    assert lessons[37]["knowledge_point_id"] == "beginner.cpp.references"
    assert lessons[38]["id"] == "beginner.cpp.files.lesson-01"
    assert lessons[38]["knowledge_point_id"] == "beginner.cpp.files"
    assert lessons[39]["id"] == "beginner.cpp.stl_basics.lesson-01"
    assert lessons[39]["knowledge_point_id"] == "beginner.cpp.stl_basics"
    assert lessons[40]["id"] == "beginner.cpp.stl_containers.lesson-01"
    assert lessons[40]["knowledge_point_id"] == "beginner.cpp.stl_containers"
    assert lessons[41]["id"] == "beginner.ds.linked_list.lesson-01"
    assert lessons[41]["knowledge_point_id"] == "beginner.ds.linked_list"
    assert lessons[42]["id"] == "beginner.ds.stack.lesson-01"
    assert lessons[42]["knowledge_point_id"] == "beginner.ds.stack"
    assert lessons[43]["id"] == "beginner.ds.queue.lesson-01"
    assert lessons[43]["knowledge_point_id"] == "beginner.ds.queue"
    assert lessons[44]["id"] == "beginner.ds.binary_tree.lesson-01"
    assert lessons[44]["knowledge_point_id"] == "beginner.ds.binary_tree"
    assert lessons[45]["id"] == "beginner.ds.tree_traversal.lesson-01"
    assert lessons[45]["knowledge_point_id"] == "beginner.ds.tree_traversal"
    assert lessons[46]["id"] == "beginner.ds.special_trees.lesson-01"
    assert lessons[46]["knowledge_point_id"] == "beginner.ds.special_trees"
    assert lessons[47]["id"] == "beginner.ds.graphs.lesson-01"
    assert lessons[47]["knowledge_point_id"] == "beginner.ds.graphs"
    assert lessons[48]["id"] == "beginner.algorithm.dfs_bfs.lesson-01"
    assert lessons[48]["knowledge_point_id"] == "beginner.algorithm.dfs_bfs"
    assert lessons[49]["id"] == "beginner.algorithm.flood_fill.lesson-01"
    assert lessons[49]["knowledge_point_id"] == "beginner.algorithm.flood_fill"
    assert lessons[50]["id"] == "beginner.algorithm.dp_intro.lesson-01"
    assert lessons[50]["knowledge_point_id"] == "beginner.algorithm.dp_intro"
    assert lessons[51]["id"] == "beginner.algorithm.dp_one_dimensional.lesson-01"
    assert lessons[51]["knowledge_point_id"] == "beginner.algorithm.dp_one_dimensional"
    assert lessons[52]["id"] == "beginner.algorithm.knapsack.lesson-01"
    assert lessons[52]["knowledge_point_id"] == "beginner.algorithm.knapsack"
    assert lessons[53]["id"] == "beginner.algorithm.complexity.lesson-01"
    assert lessons[53]["knowledge_point_id"] == "beginner.algorithm.complexity"
    assert lessons[54]["id"] == "beginner.algorithm.brute_force.lesson-01"
    assert lessons[54]["knowledge_point_id"] == "beginner.algorithm.brute_force"
    assert lessons[55]["id"] == "beginner.algorithm.simulation.lesson-01"
    assert lessons[55]["knowledge_point_id"] == "beginner.algorithm.simulation"
    assert lessons[56]["id"] == "beginner.algorithm.sorting.lesson-01"
    assert lessons[56]["knowledge_point_id"] == "beginner.algorithm.sorting"
    assert lessons[57]["id"] == "beginner.algorithm.greedy.lesson-01"
    assert lessons[57]["knowledge_point_id"] == "beginner.algorithm.greedy"
    assert lessons[58]["id"] == "beginner.algorithm.divide_conquer.lesson-01"
    assert lessons[58]["knowledge_point_id"] == "beginner.algorithm.divide_conquer"
    assert lessons[59]["id"] == "beginner.algorithm.binary_search.lesson-01"
    assert lessons[59]["knowledge_point_id"] == "beginner.algorithm.binary_search"
    assert lessons[60]["id"] == "beginner.algorithm.doubling.lesson-01"
    assert lessons[60]["knowledge_point_id"] == "beginner.algorithm.doubling"
    assert lessons[61]["id"] == "beginner.algorithm.prefix_sum.lesson-01"
    assert lessons[61]["knowledge_point_id"] == "beginner.algorithm.prefix_sum"
    assert lessons[62]["id"] == "beginner.algorithm.difference.lesson-01"
    assert lessons[62]["knowledge_point_id"] == "beginner.algorithm.difference"
    assert lessons[63]["id"] == "beginner.algorithm.numeric.lesson-01"
    assert lessons[63]["knowledge_point_id"] == "beginner.algorithm.numeric"
    assert lessons[64]["id"] == "beginner.math.number_systems.lesson-01"
    assert lessons[64]["knowledge_point_id"] == "beginner.math.number_systems"
    assert lessons[65]["id"] == "beginner.math.algebra_geometry.lesson-01"
    assert lessons[65]["knowledge_point_id"] == "beginner.math.algebra_geometry"
    assert lessons[66]["id"] == "beginner.math.number_theory.lesson-01"
    assert lessons[66]["knowledge_point_id"] == "beginner.math.number_theory"
    assert lessons[67]["id"] == "beginner.math.floor_mod.lesson-01"
    assert lessons[67]["knowledge_point_id"] == "beginner.math.floor_mod"
    assert lessons[68]["id"] == "beginner.math.gcd.lesson-01"
    assert lessons[68]["knowledge_point_id"] == "beginner.math.gcd"
    assert lessons[69]["id"] == "beginner.math.sieve.lesson-01"
    assert lessons[69]["knowledge_point_id"] == "beginner.math.sieve"
    assert lessons[70]["id"] == "beginner.math.sieve.lesson-02"
    assert lessons[70]["knowledge_point_id"] == "beginner.math.sieve"
    assert lessons[71]["id"] == "beginner.math.combinatorics.lesson-01"
    assert lessons[71]["knowledge_point_id"] == "beginner.math.combinatorics"
    assert lessons[72]["id"] == "beginner.math.pascal.lesson-01"
    assert lessons[72]["knowledge_point_id"] == "beginner.math.pascal"
    assert lessons[73]["id"] == "beginner.math.ascii.lesson-01"
    assert lessons[73]["knowledge_point_id"] == "beginner.math.ascii"


def test_computer_architecture_lesson_covers_core_components():
    lesson = get_lesson("beginner.computer.architecture.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.architecture"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("操作系统基础")


def test_operating_systems_lesson_covers_resources_files_and_processes():
    lesson = get_lesson("beginner.computer.operating_systems.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.operating_systems"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("网络与互联网")


def test_networks_lesson_covers_network_roles_and_basic_safety():
    lesson = get_lesson("beginner.computer.networks.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.networks"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("计算机发展与用途")


def test_computer_history_lesson_covers_development_and_applications():
    lesson = get_lesson("beginner.computer.history.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.history"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("NOI活动概览")


def test_noi_introduction_lesson_covers_competition_and_learning_methods():
    lesson = get_lesson("beginner.noi.history.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.noi.history"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("位与字节")


def test_bits_bytes_lesson_covers_binary_units_and_conversion():
    lesson = get_lesson("beginner.computer.bits_bytes.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.bits_bytes"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("编译与运行流程")


def test_toolchain_lesson_covers_compile_run_and_error_stages():
    lesson = get_lesson("beginner.cpp.toolchain.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.toolchain"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("文件与目录操作")


def test_file_management_lesson_covers_paths_and_safe_organization():
    lesson = get_lesson("beginner.computer.files.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.computer.files"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("集成开发环境")


def test_ide_lesson_covers_editor_build_run_and_debugger():
    lesson = get_lesson("beginner.cpp.ide.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.ide"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert lesson["next_lesson"].startswith("g++ 编译器入门")


def test_gpp_lesson_covers_standard_compile_options_and_execution():
    lesson = get_lesson("beginner.cpp.gpp.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.gpp"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [9]
    assert "g++ -std=c++17" in lesson["sections"][1]["paragraphs"][0]
    assert lesson["next_lesson"].startswith("C++ 的输入与输出")


def test_brute_force_lesson_covers_complete_candidate_enumeration():
    lesson = get_lesson("beginner.algorithm.brute_force.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.brute_force"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "j 从 i + 1 开始" in lesson["sections"][2]["paragraphs"][1]
    assert lesson["next_lesson"].startswith("模拟")


def test_simulation_lesson_covers_state_and_ordered_operations():
    lesson = get_lesson("beginner.algorithm.simulation.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.simulation"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "for (char c : moves)" in lesson["sections"][2]["code"]
    assert lesson["sections"][2]["output"] == "1 1"
    assert lesson["next_lesson"].startswith("基础排序")


def test_greedy_lesson_covers_activity_selection_and_counterexample():
    lesson = get_lesson("beginner.algorithm.greedy.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.greedy"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "start >= last_end" in lesson["sections"][2]["code"]
    assert "3 枚硬币" in lesson["sections"][3]["paragraphs"][0]
    assert lesson["next_lesson"].startswith("分治思想")


def test_divide_conquer_lesson_covers_split_solve_and_combine():
    lesson = get_lesson("beginner.algorithm.divide_conquer.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.divide_conquer"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "sum(a, left, mid)" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("二分查找")


def test_binary_search_lesson_covers_sorted_range_and_boundaries():
    lesson = get_lesson("beginner.algorithm.binary_search.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.binary_search"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "left = mid + 1" in lesson["sections"][2]["code"]
    assert "right = mid" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("倍增思想")


def test_prefix_sum_lesson_covers_build_and_range_query():
    lesson = get_lesson("beginner.algorithm.prefix_sum.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.prefix_sum"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "prefix[r+1] - prefix[l]" in lesson["sections"][2]["paragraphs"][0]
    assert lesson["next_lesson"].startswith("差分")


def test_difference_lesson_covers_two_boundary_updates():
    lesson = get_lesson("beginner.algorithm.difference.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.difference"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "diff[l] 增加 x" in lesson["sections"][1]["paragraphs"][1]
    assert "diff[r+1] 减少 x" in lesson["sections"][1]["paragraphs"][1]
    assert lesson["sections"][2]["output"] == "2 3 3 -1 1"
    assert lesson["next_lesson"].startswith("整数数值处理")


def test_numeric_lesson_covers_digit_processing_and_integer_ranges():
    lesson = get_lesson("beginner.algorithm.numeric.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.numeric"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "n % 10" in lesson["sections"][1]["paragraphs"][0]
    assert "static_cast<long long>(a) * b" in lesson["sections"][3]["code"]
    assert lesson["next_lesson"].startswith("进制与数制转换")


def test_number_theory_lesson_covers_factors_and_prime_testing():
    lesson = get_lesson("beginner.math.number_theory.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.number_theory"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert "d <= n / d" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("取整与模运算")


def test_algebra_geometry_lesson_covers_formulas_and_numeric_precision():
    lesson = get_lesson("beginner.math.algebra_geometry.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.algebra_geometry"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert "base * height / 2.0" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("初等数论")


def test_gcd_lesson_covers_euclidean_algorithm_and_lcm():
    lesson = get_lesson("beginner.math.gcd.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.gcd"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert "a%b" in lesson["sections"][2]["paragraphs"][1]
    assert lesson["sections"][2]["output"] == "6"
    assert lesson["sections"][3]["output"] == "6 36"
    assert lesson["next_lesson"].startswith("筛法")


def test_sieve_lesson_covers_prime_marking_and_bounds():
    lesson = get_lesson("beginner.math.sieve.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.sieve"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert "p * p" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("线性筛")


def test_combinatorics_lesson_covers_counting_and_combinations():
    lesson = get_lesson("beginner.math.combinatorics.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.combinatorics"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [17]
    assert "C(n,k)" in lesson["sections"][3]["paragraphs"][2]
    assert lesson["next_lesson"].startswith("杨辉三角")


def test_pascal_lesson_covers_binomial_recurrence():
    lesson = get_lesson("beginner.math.pascal.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.pascal"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [17]
    assert "c[i - 1][j - 1] + c[i - 1][j]" in lesson["sections"][3]["code"]
    assert lesson["next_lesson"].startswith("ASCII编码")


def test_next_lesson_descriptions_match_published_sequence():
    summaries = list_lessons("beginner")

    for index, summary in enumerate(summaries[:-1]):
        current = get_lesson(summary["id"])
        following = get_lesson(summaries[index + 1]["id"])

        assert current is not None
        assert following is not None
        following_point = get_knowledge_point(following["knowledge_point_id"])
        assert following_point is not None
        expected_title = following_point["title"]
        assert expected_title.replace(" ", "") in current["next_lesson"].replace(" ", ""), (
            current["id"],
            current["next_lesson"],
            following["id"],
            following["title"],
        )


def test_published_lessons_match_official_syllabus_knowledge_point_and_page():
    for summary in list_lessons("beginner"):
        lesson = get_lesson(summary["id"])

        assert lesson is not None
        point = get_knowledge_point(lesson["knowledge_point_id"])
        assert point is not None, lesson["knowledge_point_id"]
        assert lesson["source"]["syllabus"] == "CCF-NOI-2025"
        assert lesson["source"]["printed_pages"] == [point["source_page"]], (
            lesson["knowledge_point_id"],
            lesson["source"]["printed_pages"],
            point["source_page"],
        )


def test_input_output_lesson_points_to_identifiers_lesson():
    lesson = get_lesson("beginner.cpp.input_output.lesson-01")

    assert lesson is not None
    assert lesson["next_lesson"].startswith("标识符与表达式")


def test_lesson_contains_complete_teaching_sections():
    lesson = get_lesson("beginner.cpp.input_output.lesson-01")

    assert lesson is not None
    assert len(lesson["objectives"]) >= 4
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) >= 2
    assert lesson["next_lesson"]
    assert len(lesson["sections"]) >= 5
    assert len(lesson["common_mistakes"]) >= 4
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) >= 4
    assert lesson["source"]["printed_pages"] == [10]


def test_input_output_lesson_covers_scanf_printf_formatting():
    lesson = get_lesson("beginner.cpp.input_output.lesson-01")

    assert lesson is not None
    assert "scanf" in lesson["sections"][3]["paragraphs"][0]
    assert "std::scanf" in lesson["sections"][3]["code"]
    assert "std::printf" in lesson["sections"][3]["code"]
    assert "%lf" in lesson["sections"][3]["code"]
    assert lesson["sections"][3]["input"] == "7 3.14159"
    assert lesson["sections"][3]["output"] == "7 3.14"


def test_lesson_code_sample_uses_valid_newline_character_literal():
    lesson = get_lesson("beginner.cpp.input_output.lesson-01")

    assert lesson is not None
    code = lesson["sections"][1]["code"]
    assert "cout << age << '\\n';" in code
    assert "<< \\n;" not in code


def test_lesson_navigation_stays_within_beginner_sequence():
    first = get_lesson("beginner.computer.architecture.lesson-01")
    middle = get_lesson("beginner.cpp.math_functions.lesson-01")
    last = get_lesson("beginner.math.ascii.lesson-01")

    assert first is not None
    assert first["previous_lesson_id"] is None
    assert first["next_lesson_id"] == "beginner.computer.operating_systems.lesson-01"

    assert middle is not None
    assert middle["previous_lesson_id"] == "beginner.cpp.bitwise.lesson-01"
    assert middle["next_lesson_id"] == "beginner.cpp.branches.lesson-01"

    assert last is not None
    assert last["next_lesson_id"] is None


def test_unknown_lesson_is_not_returned():
    assert get_lesson("not-a-real-lesson") is None


def test_lesson_routes_require_authentication_and_return_content():
    app.dependency_overrides[get_authenticated_user] = lambda: SimpleNamespace(role="student")
    try:
        with TestClient(app) as client:
            list_response = client.get("/api/v1/lessons?stage=beginner")
            detail_response = client.get("/api/v1/lessons/beginner.cpp.input_output.lesson-01")
            missing_response = client.get("/api/v1/lessons/not-a-real-lesson")

        assert list_response.status_code == 200
        assert len(list_response.json()["items"]) == 74
        assert detail_response.status_code == 200
        assert detail_response.json()["title"] == "C++ 的输入与输出"
        assert detail_response.json()["previous_lesson_id"] == "beginner.cpp.gpp.lesson-01"
        assert detail_response.json()["next_lesson_id"] == "beginner.cpp.identifiers.lesson-01"
        assert missing_response.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_constants_variables_lesson_covers_type_selection_and_scope():
    lesson = get_lesson("beginner.cpp.constants_variables.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.constants_variables"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"]
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "long long" in lesson["sections"][2]["code"]
    assert "const double PI" in lesson["sections"][3]["code"]
    assert "total / 3.0" in lesson["sections"][4]["code"]


def test_constants_variables_lesson_returns_detached_content():
    lesson = get_lesson("beginner.cpp.constants_variables.lesson-01")

    assert lesson is not None
    lesson["title"] = "被修改的标题"

    fresh_lesson = get_lesson("beginner.cpp.constants_variables.lesson-01")
    assert fresh_lesson is not None
    assert fresh_lesson["title"] == "认识常量与变量"


def test_basic_types_lesson_covers_ranges_precision_and_conversion():
    lesson = get_lesson("beginner.cpp.basic_types.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.basic_types"
    assert len(lesson["objectives"]) == 7
    assert any("字符编码" in objective for objective in lesson["objectives"])
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 4
    assert lesson["next_lesson"]
    assert len(lesson["sections"]) == 8
    assert len(lesson["common_mistakes"]) == 9
    assert len(lesson["exercises"]) == 4
    assert len(lesson["mastery_check"]) == 8
    assert "static_cast<double>(a)" in lesson["sections"][4]["code"]
    assert "setprecision(2)" in lesson["sections"][5]["code"]
    assert "std::fixed" in lesson["sections"][7]["code"]
    assert "std::setprecision(3)" in lesson["sections"][7]["code"]
    assert lesson["sections"][7]["input"] == "500.0 3"
    assert lesson["sections"][7]["output"] == "166.667\n6"


def test_p5706_fixed_precision_handles_zero_and_integer_output(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.basic_types.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("八、综合例题：浮点除法")
    )
    exercise = next(item for item in lesson["exercises"] if item["id"] == "lesson03-ex4")
    assert exercise["output"] == "0.000\n2"

    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5706_fixed_precision.cpp"
    binary_path = tmp_path / "p5706_fixed_precision"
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

    cases = [
        ("500.0 3", "166.667\n6"),
        ("0 1", "0.000\n2"),
        ("1 2", "0.500\n4"),
        ("1 8", "0.125\n16"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected + "\n"


def test_all_published_cpp_examples_compile_with_cpp17(tmp_path: Path):
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    for lesson_summary in list_lessons("beginner"):
        lesson = get_lesson(lesson_summary["id"])
        assert lesson is not None
        for index, section in enumerate(lesson["sections"]):
            code = section.get("code")
            if not code:
                continue

            source_path = tmp_path / f"{lesson['id'].replace('.', '_')}_{index}.cpp"
            binary_path = source_path.with_suffix("")
            source_path.write_text(code, encoding="utf-8")
            result = subprocess.run(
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
            assert result.returncode == 0, f"{section['heading']}: {result.stderr}"

            expected_output = section.get("output")
            sample_input = section.get("input", "")
            needs_input = any(token in code for token in ("cin", "scanf", "getchar", "getline"))
            expected_files = section.get("expected_files", {})
            check_stdout = section.get("stdout_check", True) and expected_output is not None
            if (
                section.get("runtime_check", True)
                and (check_stdout or expected_files)
                and (sample_input or not needs_input or section.get("sample_files"))
            ):
                runtime_dir = tmp_path / f"runtime_{lesson['id'].replace('.', '_')}_{index}"
                runtime_dir.mkdir()
                for filename, contents in section.get("sample_files", {}).items():
                    sample_path = runtime_dir / filename
                    sample_path.parent.mkdir(parents=True, exist_ok=True)
                    sample_path.write_text(contents, encoding="utf-8")
                execution = subprocess.run(
                    [str(binary_path)],
                    input=sample_input,
                    cwd=runtime_dir,
                    capture_output=True,
                    check=False,
                    text=True,
                    timeout=3,
                )
                assert execution.returncode == 0, f"{section['heading']}: {execution.stderr}"
                if check_stdout:
                    actual_lines = [
                        line.rstrip()
                        for line in execution.stdout.replace("\r\n", "\n").rstrip("\n").split("\n")
                    ]
                    expected_lines = [
                        line.rstrip()
                        for line in expected_output.replace("\r\n", "\n").rstrip("\n").split("\n")
                    ]
                    assert actual_lines == expected_lines, (
                        f"{lesson['title']} / {section['heading']}: "
                        f"expected {expected_output!r}, got {execution.stdout!r}"
                    )
                for filename, expected_contents in expected_files.items():
                    output_path = runtime_dir / filename
                    assert output_path.is_file(), f"{section['heading']}: missing {filename}"
                    assert output_path.read_text(encoding="utf-8") == expected_contents


def test_headers_namespaces_lesson_covers_includes_and_std_scope():
    lesson = get_lesson("beginner.cpp.headers_namespaces.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.headers_namespaces"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"]
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "#include <iostream>" in lesson["sections"][0]["code"]
    assert "std::cout" in lesson["sections"][2]["code"]


def test_build_debug_lesson_covers_error_types_and_workflow():
    lesson = get_lesson("beginner.cpp.build_debug.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.build_debug"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("基本运算符")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "g++ -std=c++17" in lesson["sections"][1]["paragraphs"][1]
    assert "static_cast<double>" in lesson["sections"][4]["code"]


def test_identifiers_expressions_lesson_covers_names_literals_and_precedence():
    lesson = get_lesson("beginner.cpp.identifiers.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.identifiers"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"]
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "static_cast<double>(a)" in lesson["sections"][3]["code"]
    assert "std::setprecision(2)" in lesson["sections"][5]["code"]


def test_operators_lesson_covers_arithmetic_relational_and_logical_operators():
    lesson = get_lesson("beginner.cpp.operators.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.operators"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("自增与自减")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "age >= 10 && age <= 15" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_increment_lesson_explains_prefix_postfix_and_safe_usage():
    lesson = get_lesson("beginner.cpp.increment.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.increment"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("条件运算符")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "int y = ++x" in lesson["sections"][1]["code"]
    assert "int y = x++" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_conditional_operator_lesson_covers_ternary_expression_and_usage():
    lesson = get_lesson("beginner.cpp.conditional.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.conditional"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("位运算基础")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert " ? " in lesson["sections"][1]["code"]
    assert " : " in lesson["sections"][1]["code"]
    assert lesson["sections"][3]["output"] == "0"
    assert lesson["sections"][4]["output"] == "1"
    assert lesson["source"]["printed_pages"] == [10]


def test_branches_lesson_covers_if_else_and_switch():
    lesson = get_lesson("beginner.cpp.branches.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.branches"
    assert len(lesson["objectives"]) == 11
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 7
    assert lesson["next_lesson"].startswith("循环结构")
    assert len(lesson["sections"]) == 11
    assert len(lesson["common_mistakes"]) == 15
    assert len(lesson["exercises"]) == 8
    assert len(lesson["mastery_check"]) == 12
    assert "if (" in lesson["sections"][0]["code"]
    assert "switch (" in lesson["sections"][4]["code"]
    assert "x == 0 || x == 1" in lesson["sections"][6]["code"]
    assert "local_time < luogu_time" in lesson["sections"][7]["code"]
    assert "p1 && p2" in lesson["sections"][8]["code"]
    assert "year % 400 == 0" in lesson["sections"][9]["code"]
    assert "year % 400 == 0" in lesson["sections"][10]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_p5712_apples_example_handles_singular_and_plural_outputs(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.branches.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("七、if/else 综合例题：根据数量")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5712_apples.cpp"
    binary_path = tmp_path / "p5712_apples"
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

    cases = [
        ("0", "Today, I ate 0 apple."),
        ("1", "Today, I ate 1 apple."),
        ("2", "Today, I ate 2 apples."),
        ("100", "Today, I ate 100 apples."),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_leap_year_month_days_example_handles_century_boundaries(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.branches.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("十一、综合例题：判断闰年")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "leap_year_month_days.cpp"
    binary_path = tmp_path / "leap_year_month_days"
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

    cases = [
        ("1900 2", "28"),
        ("2000 2", "29"),
        ("2019 2", "28"),
        ("2020 2", "29"),
        ("2020 4", "30"),
        ("2020 1", "31"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_p5711_leap_year_example_outputs_numeric_boolean_cases(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.branches.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("十、基础例题：单独判断闰年")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5711_leap_year.cpp"
    binary_path = tmp_path / "p5711_leap_year"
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

    for sample_input, expected in [
        ("1900", "0"),
        ("2000", "1"),
        ("2019", "0"),
        ("2020", "1"),
        ("1582", "0"),
    ]:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_p5713_team_system_cost_example_chooses_faster_option(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.branches.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("八、综合例题：比较两种方案")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5713_team_cost.cpp"
    binary_path = tmp_path / "p5713_team_cost"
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

    cases = [
        ("2", "Local"),
        ("5", "Local"),
        ("6", "Luogu"),
        ("100", "Luogu"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_p5710_compound_boolean_conditions_cover_all_truth_combinations(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.branches.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("九、复合条件：同时、至少一个")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5710_compound_conditions.cpp"
    binary_path = tmp_path / "p5710_compound_conditions"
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

    cases = [
        ("6", "1 1 0 0"),
        ("5", "0 1 1 0"),
        ("2", "0 1 1 0"),
        ("3", "0 0 0 1"),
        ("12", "1 1 0 0"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_loops_lesson_covers_for_while_do_while_and_control_flow():
    lesson = get_lesson("beginner.cpp.loops.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.loops"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("多层循环")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "for (" in lesson["sections"][1]["code"]
    assert "while (" in lesson["sections"][2]["code"]
    assert "do {" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_nested_loops_lesson_covers_execution_order_and_iteration_counts():
    lesson = get_lesson("beginner.cpp.nested_loops.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.nested_loops"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("结构化程序设计")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "for (int i" in lesson["sections"][1]["code"]
    assert "for (int j" in lesson["sections"][1]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_program_design_lesson_covers_structured_control_and_decomposition():
    lesson = get_lesson("beginner.cpp.program_design.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.program_design"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("流程图与算法描述")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 6
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "if (" in lesson["sections"][1]["code"]
    assert "for (" in lesson["sections"][1]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_flowcharts_lesson_covers_algorithm_steps_and_flow_symbols():
    lesson = get_lesson("beginner.cpp.flowcharts.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.flowcharts"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("一维数组")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 6
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "std::cin" in lesson["sections"][2]["code"]
    assert "if (" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_arrays_lesson_covers_indexing_traversal_and_bounds():
    lesson = get_lesson("beginner.cpp.arrays.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.arrays"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("多维数组")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "a[i]" in lesson["sections"][2]["code"]
    assert "maximum = a[0]" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_multidimensional_arrays_lesson_covers_rows_columns_and_traversal():
    lesson = get_lesson("beginner.cpp.multidimensional_arrays.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.multidimensional_arrays"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("字符数组")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "a[0][0]" in lesson["sections"][1]["code"]
    assert "for (int j" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_char_arrays_lesson_covers_terminator_and_bounded_input():
    lesson = get_lesson("beginner.cpp.char_arrays.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.char_arrays"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("string 字符串")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "\\0" in lesson["sections"][1]["code"]
    assert "std::setw(21)" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_string_lesson_covers_input_length_indexing_and_concatenation():
    lesson = get_lesson("beginner.cpp.string.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.string"
    assert len(lesson["objectives"]) == 8
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 3
    assert lesson["next_lesson"].startswith("函数定义与调用")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 9
    assert len(lesson["exercises"]) == 4
    assert len(lesson["mastery_check"]) == 8
    assert "#include <string>" in lesson["sections"][0]["code"]
    assert "std::getline" in lesson["sections"][1]["code"]
    assert "word.size()" in lesson["sections"][2]["code"]
    assert "std::reverse" in lesson["sections"][5]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_p5705_string_reversal_preserves_decimal_and_zero_digits(tmp_path: Path):
    lesson = get_lesson("beginner.cpp.string.lesson-01")
    assert lesson is not None
    section = next(
        section
        for section in lesson["sections"]
        if section["heading"].startswith("六、使用 std::reverse")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5705_string_reverse.cpp"
    binary_path = tmp_path / "p5705_string_reverse"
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

    cases = [
        ("123.4", "4.321"),
        ("100.0", "0.001"),
        ("900.1", "1.009"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_functions_lesson_covers_definition_call_parameters_and_return():
    lesson = get_lesson("beginner.cpp.functions.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.functions"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("值传递与引用传递")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "int add(int a, int b)" in lesson["sections"][1]["code"]
    assert "void printMessage()" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_parameters_lesson_covers_value_and_reference_passing():
    lesson = get_lesson("beginner.cpp.parameters.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.parameters"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("变量作用域")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "void changeValue(int x)" in lesson["sections"][0]["code"]
    assert "void changeValue(int &x)" in lesson["sections"][1]["code"]
    assert "void swapValues(int &a, int &b)" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_scope_lesson_covers_local_global_and_block_scope():
    lesson = get_lesson("beginner.cpp.scope.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.scope"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("递归函数")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "int inside = 20" in lesson["sections"][1]["code"]
    assert "int total = 0" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_recursion_lesson_covers_base_case_and_recursive_relation():
    lesson = get_lesson("beginner.cpp.recursion.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.recursion"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("结构体")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "if (n == 1)" in lesson["sections"][1]["code"]
    assert "factorial(n - 1)" in lesson["sections"][1]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_struct_lesson_covers_definition_members_arrays_and_functions():
    lesson = get_lesson("beginner.cpp.struct.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.struct"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("联合体")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "struct Student" in lesson["sections"][1]["code"]
    assert "students[i].score" in lesson["sections"][3]["code"]
    assert "Student &s" in lesson["sections"][4]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_union_lesson_covers_shared_storage_and_struct_difference():
    lesson = get_lesson("beginner.cpp.union.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.union"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("指针基础")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "union Data" in lesson["sections"][1]["code"]
    assert "struct Record" in lesson["sections"][3]["code"]
    assert "union Choice" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_pointers_lesson_covers_address_dereference_and_nullptr():
    lesson = get_lesson("beginner.cpp.pointers.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.pointers"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("引用基础")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "int* p = &x" in lesson["sections"][1]["code"]
    assert "*p = 40" in lesson["sections"][2]["code"]
    assert "nullptr" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_references_lesson_covers_alias_binding_and_const_reference():
    lesson = get_lesson("beginner.cpp.references.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.references"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("文件读写")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "int& ref = x" in lesson["sections"][0]["code"]
    assert "const int& value" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_file_io_lesson_covers_stream_types_and_open_checks():
    lesson = get_lesson("beginner.cpp.files.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.files"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("常用 STL 工具")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "std::ifstream" in lesson["sections"][1]["code"]
    assert "std::ofstream" in lesson["sections"][2]["code"]
    assert "std::ios::app" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [11]


def test_stl_basics_lesson_covers_min_max_swap_and_sort():
    lesson = get_lesson("beginner.cpp.stl_basics.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.stl_basics"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("基础 STL 容器")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "std::min" in lesson["sections"][1]["code"]
    assert "std::swap" in lesson["sections"][2]["code"]
    assert "std::sort(a, a + 5)" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_stl_containers_lesson_covers_vector_stack_queue_and_list():
    lesson = get_lesson("beginner.cpp.stl_containers.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.stl_containers"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("链表")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "std::vector<int>" in lesson["sections"][1]["code"]
    assert "std::stack<int>" in lesson["sections"][2]["code"]
    assert "std::queue<int>" in lesson["sections"][3]["code"]
    assert "std::list<int>" in lesson["sections"][4]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_linked_list_lesson_covers_nodes_traversal_and_head_insertion():
    lesson = get_lesson("beginner.ds.linked_list.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.linked_list"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("栈")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "struct Node" in lesson["sections"][1]["code"]
    assert "p = p->next" in lesson["sections"][2]["code"]
    assert "new Node{10, head}" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_stack_lesson_covers_lifo_and_array_implementation():
    lesson = get_lesson("beginner.ds.stack.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.stack"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("队列")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "top = -1" in lesson["sections"][2]["code"]
    assert "a[++top] = 10" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_queue_lesson_covers_fifo_and_array_implementation():
    lesson = get_lesson("beginner.ds.queue.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.queue"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("二叉树基础")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "front = 0" in lesson["sections"][2]["code"]
    assert "rear = -1" in lesson["sections"][2]["code"]
    assert "a[++rear] = 10" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_binary_tree_lesson_covers_nodes_children_and_representations():
    lesson = get_lesson("beginner.ds.binary_tree.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.binary_tree"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("二叉树遍历")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "struct TreeNode" in lesson["sections"][3]["code"]
    assert "root->left" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_tree_traversal_lesson_covers_pre_in_post_order():
    lesson = get_lesson("beginner.ds.tree_traversal.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.tree_traversal"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("常见特殊树")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "void preorder" in lesson["sections"][1]["code"]
    assert "void inorder" in lesson["sections"][2]["code"]
    assert "void postorder" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_special_trees_lesson_distinguishes_complete_bst_heap_and_huffman():
    lesson = get_lesson("beginner.ds.special_trees.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.special_trees"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("图的基本概念")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "完全二叉树" in lesson["sections"][0]["paragraphs"][0]
    assert "二叉搜索树" in lesson["sections"][1]["heading"]
    assert "哈夫曼树" in lesson["sections"][3]["heading"]
    assert lesson["source"]["printed_pages"] == [12]


def test_graphs_lesson_covers_graph_types_and_representations():
    lesson = get_lesson("beginner.ds.graphs.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.ds.graphs"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("深度与广度优先搜索")
    assert len(lesson["sections"]) == 6
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "int g[3][3]" in lesson["sections"][3]["code"]
    assert "std::vector<std::vector<int>>" in lesson["sections"][4]["code"]
    assert lesson["source"]["printed_pages"] == [12]


def test_graph_traversal_lesson_covers_dfs_bfs_and_visited():
    lesson = get_lesson("beginner.algorithm.dfs_bfs.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.dfs_bfs"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("Flood Fill")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "void dfs(int u)" in lesson["sections"][1]["code"]
    assert "std::queue<int>" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_flood_fill_lesson_covers_grid_bounds_and_visited_marking():
    lesson = get_lesson("beginner.algorithm.flood_fill.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.flood_fill"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("动态规划入门")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "std::queue<std::pair<int, int>>" in lesson["sections"][2]["code"]
    assert "grid[nx][ny] = 2" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_dp_intro_lesson_covers_state_transition_and_boundaries():
    lesson = get_lesson("beginner.algorithm.dp_intro.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.dp_intro"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("一维动态规划")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "dp[i] = dp[i - 1] + dp[i - 2]" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_one_dimensional_dp_lesson_covers_state_order_and_rolling_variables():
    lesson = get_lesson("beginner.algorithm.dp_one_dimensional.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.dp_one_dimensional"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("基础背包问题")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "dp[i] = dp[i - 1] + dp[i - 2]" in lesson["sections"][2]["code"]
    assert "long long nextValue" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_knapsack_lesson_covers_01_state_and_reverse_capacity_loop():
    lesson = get_lesson("beginner.algorithm.knapsack.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.knapsack"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("复杂度分析")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "dp[i - 1][j - weight[i]]" in lesson["sections"][2]["code"]
    assert "for (int j = W; j >= weight[i]; --j)" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_complexity_lesson_covers_time_space_and_loop_growth():
    lesson = get_lesson("beginner.algorithm.complexity.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.complexity"
    assert len(lesson["objectives"]) == 7
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("枚举与暴力")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 7
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 7
    assert "for (int i = 0; i < n; ++i)" in lesson["sections"][2]["code"]
    assert "for (int j = 0; j < n; ++j)" in lesson["sections"][2]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_sorting_lesson_covers_bubble_selection_insertion_and_counting():
    lesson = get_lesson("beginner.algorithm.sorting.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.sorting"
    assert len(lesson["objectives"]) == 8
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 3
    assert lesson["next_lesson"].startswith("贪心算法")
    assert len(lesson["sections"]) == 7
    assert len(lesson["common_mistakes"]) == 9
    assert len(lesson["exercises"]) == 4
    assert len(lesson["mastery_check"]) == 8
    assert "std::swap" in lesson["sections"][1]["code"]
    assert "minIndex" in lesson["sections"][2]["code"]
    assert "int key = a[i]" in lesson["sections"][3]["code"]
    assert "count[a[i]]" in lesson["sections"][4]["code"]
    assert "std::swap(a, b)" in lesson["sections"][6]["code"]
    assert lesson["source"]["printed_pages"] == [15]


def test_p5715_three_number_sorting_handles_permutations_and_duplicates(tmp_path: Path):
    lesson = get_lesson("beginner.algorithm.sorting.lesson-01")
    assert lesson is not None
    section = next(
        section for section in lesson["sections"] if section["heading"].startswith("七、三数排序")
    )
    compiler = shutil.which("g++")
    if compiler is None:
        import pytest

        pytest.skip("g++ is not installed in this environment")

    source_path = tmp_path / "p5715_three_sort.cpp"
    binary_path = tmp_path / "p5715_three_sort"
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

    cases = [
        ("3 1 2", "1 2 3"),
        ("1 2 3", "1 2 3"),
        ("3 2 1", "1 2 3"),
        ("5 5 1", "1 5 5"),
        ("0 100 50", "0 50 100"),
        ("100 0 0", "0 0 100"),
    ]
    for sample_input, expected in cases:
        result = subprocess.run(
            [str(binary_path)],
            input=sample_input,
            capture_output=True,
            check=False,
            text=True,
            timeout=3,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == expected


def test_bitwise_lesson_covers_bitwise_operators_and_safe_shifts():
    lesson = get_lesson("beginner.cpp.bitwise.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.bitwise"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("常用数学函数")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "a & b" in lesson["sections"][1]["code"]
    assert "n & 1" in lesson["sections"][4]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_math_functions_lesson_covers_common_functions_and_precision():
    lesson = get_lesson("beginner.cpp.math_functions.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.cpp.math_functions"
    assert len(lesson["objectives"]) == 5
    assert lesson["core_idea"]
    assert len(lesson["classroom_exercises"]) == 2
    assert lesson["next_lesson"].startswith("分支结构")
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert "std::sqrt" in lesson["sections"][1]["code"]
    assert "std::floor" in lesson["sections"][2]["code"]
    assert "static_cast<double>(a)" in lesson["sections"][3]["code"]
    assert lesson["source"]["printed_pages"] == [10]


def test_doubling_lesson_covers_binary_exponentiation_and_modulo_safety():
    lesson = get_lesson("beginner.algorithm.doubling.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.algorithm.doubling"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [14]
    assert "base = base * base % mod" in lesson["sections"][2]["code"]
    assert "n /= 2" in lesson["sections"][2]["code"]
    assert lesson["sections"][2]["output"] == "243"
    assert lesson["next_lesson"].startswith("前缀和")


def test_number_systems_lesson_covers_base_conversion_and_place_values():
    lesson = get_lesson("beginner.math.number_systems.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.number_systems"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert lesson["sections"][2]["output"] == "11010"
    assert lesson["sections"][3]["output"] == "42"
    assert "digits[n % base]" in lesson["sections"][2]["code"]
    assert lesson["next_lesson"].startswith("初等代数与几何")


def test_floor_mod_lesson_covers_negative_division_and_modulo():
    lesson = get_lesson("beginner.math.floor_mod.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.floor_mod"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert lesson["sections"][0]["output"] == "2\n-2"
    assert lesson["sections"][2]["output"] == "3"
    assert lesson["sections"][4]["output"] == "-3"
    assert lesson["next_lesson"].startswith("最大公约数")


def test_linear_sieve_lesson_covers_unique_composite_marking():
    lesson = get_lesson("beginner.math.sieve.lesson-02")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.sieve"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [16]
    assert "if (i % p == 0)" in lesson["sections"][2]["code"]
    assert "p > n / i" in lesson["sections"][2]["code"]
    assert lesson["sections"][2]["output"] == "2 3 5 7 11 13 17 19"
    assert lesson["next_lesson"].startswith("组合计数基础")


def test_ascii_lesson_covers_character_codes_and_digit_conversion():
    lesson = get_lesson("beginner.math.ascii.lesson-01")

    assert lesson is not None
    assert lesson["knowledge_point_id"] == "beginner.math.ascii"
    assert len(lesson["objectives"]) == 5
    assert len(lesson["sections"]) == 5
    assert len(lesson["common_mistakes"]) == 5
    assert len(lesson["exercises"]) == 3
    assert len(lesson["mastery_check"]) == 6
    assert lesson["source"]["printed_pages"] == [17]
    assert lesson["sections"][1]["output"] == "65\n97\n48"
    assert lesson["sections"][2]["output"] == "7\n5"
    assert lesson["sections"][3]["output"] == "G"
    assert lesson["next_lesson"].startswith("阶段复习")


def test_verified_luogu_practice_mappings_are_attached_to_matching_lessons():
    arrays = get_lesson("beginner.cpp.arrays.lesson-01")
    loops = get_lesson("beginner.cpp.loops.lesson-01")
    nested_loops = get_lesson("beginner.cpp.nested_loops.lesson-01")
    binary_search = get_lesson("beginner.algorithm.binary_search.lesson-01")
    basic_types = get_lesson("beginner.cpp.basic_types.lesson-01")
    branches = get_lesson("beginner.cpp.branches.lesson-01")
    strings = get_lesson("beginner.cpp.string.lesson-01")
    operators = get_lesson("beginner.cpp.operators.lesson-01")
    sorting = get_lesson("beginner.algorithm.sorting.lesson-01")
    greedy = get_lesson("beginner.algorithm.greedy.lesson-01")

    assert arrays is not None
    assert loops is not None
    assert nested_loops is not None
    assert binary_search is not None
    assert sorting is not None
    assert operators is not None
    assert basic_types is not None
    assert branches is not None
    assert strings is not None
    assert greedy is not None
    assert [item["problem_id"] for item in arrays["luogu_problems"]] == ["P1046", "P1427"]
    assert [item["problem_id"] for item in loops["luogu_problems"]] == ["P5722", "P5720", "P5718"]
    assert [item["problem_id"] for item in nested_loops["luogu_problems"]] == ["P1428"]
    assert [item["problem_id"] for item in binary_search["luogu_problems"]] == ["P2249"]
    assert binary_search["luogu_problems"][0]["practice_level"] == "迁移挑战"
    assert binary_search["luogu_problems"][0]["difficulty"] == "普及−"
    assert [item["problem_id"] for item in sorting["luogu_problems"]] == ["P5715", "P1059"]
    assert sorting["luogu_problems"][0]["practice_level"] == "基础巩固"
    assert sorting["luogu_problems"][0]["difficulty"] == "入门"
    assert "三个整数" in sorting["luogu_problems"][0]["recommendation_reason"]
    assert sorting["luogu_problems"][1]["practice_level"] == "迁移挑战"
    assert sorting["luogu_problems"][1]["difficulty"] == "普及−"
    assert any(
        section["heading"].startswith("七、三数排序") and "std::swap" in section["code"]
        for section in sorting["sections"]
    )
    assert [item["problem_id"] for item in greedy["luogu_problems"]] == ["P1803"]
    assert greedy["luogu_problems"][0]["practice_level"] == "迁移挑战"
    assert greedy["luogu_problems"][0]["difficulty"] == "普及−"
    assert "本站教学分层判断" in greedy["luogu_problems"][0]["difficulty_basis"]
    assert "官方题面未显示" in greedy["luogu_problems"][0]["difficulty_basis"]
    assert "结束时间" in greedy["luogu_problems"][0]["recommendation_reason"]
    assert [item["problem_id"] for item in operators["luogu_problems"]] == ["P5703"]
    assert operators["luogu_problems"][0]["practice_level"] == "基础巩固"
    assert operators["luogu_problems"][0]["difficulty"] == "入门"
    assert "乘法" in operators["luogu_problems"][0]["recommendation_reason"]
    assert [item["problem_id"] for item in basic_types["luogu_problems"]] == [
        "P5704",
        "P5706",
    ]
    assert basic_types["luogu_problems"][0]["practice_level"] == "基础巩固"
    assert basic_types["luogu_problems"][0]["difficulty"] == "入门"
    assert "大写" in basic_types["luogu_problems"][0]["recommendation_reason"]
    assert basic_types["luogu_problems"][1]["practice_level"] == "基础巩固"
    assert basic_types["luogu_problems"][1]["difficulty"] == "入门"
    assert "三位小数" in basic_types["luogu_problems"][1]["recommendation_reason"]
    assert [item["problem_id"] for item in branches["luogu_problems"]] == [
        "P5712",
        "P5713",
        "P5710",
        "P5711",
        "P5716",
    ]
    assert branches["luogu_problems"][0]["practice_level"] == "基础巩固"
    assert branches["luogu_problems"][1]["practice_level"] == "基础巩固"
    assert branches["luogu_problems"][2]["practice_level"] == "综合应用"
    assert branches["luogu_problems"][3]["practice_level"] == "基础巩固"
    assert branches["luogu_problems"][4]["practice_level"] == "综合应用"
    assert "单数" in branches["luogu_problems"][0]["recommendation_reason"]
    assert "本地配置" in branches["luogu_problems"][1]["recommendation_reason"]
    assert "至少满足一个" in branches["luogu_problems"][2]["recommendation_reason"]
    assert "1 或 0" in branches["luogu_problems"][3]["recommendation_reason"]
    assert branches["luogu_problems"][4]["difficulty"] == "入门"
    assert "月份" in branches["luogu_problems"][4]["recommendation_reason"]
    assert any(
        section["heading"].startswith("十一、综合例题：判断闰年")
        and "year % 400 == 0" in section["code"]
        and "year % 100 != 0" in section["code"]
        for section in branches["sections"]
    )
    assert [item["problem_id"] for item in strings["luogu_problems"]] == ["P5705"]
    assert strings["luogu_problems"][0]["practice_level"] == "综合应用"
    assert strings["luogu_problems"][0]["difficulty"] == "入门"
    assert "std::reverse" in strings["luogu_problems"][0]["recommendation_reason"]
    assert any(
        section["heading"].startswith("六、使用 std::reverse")
        and "std::reverse(number.begin(), number.end())" in section["code"]
        for section in strings["sections"]
    )
    assert any(
        section["heading"].startswith("七、字符转换")
        and "<cctype>" in section["code"]
        and "std::toupper" in section["code"]
        for section in basic_types["sections"]
    )

    for lesson in (
        arrays,
        loops,
        nested_loops,
        binary_search,
        sorting,
        greedy,
        operators,
        basic_types,
        strings,
        branches,
    ):
        for problem in lesson["luogu_problems"]:
            assert problem["verification_status"] == "verified"
            assert problem["url"] == f"https://www.luogu.com.cn/problem/{problem['problem_id']}"
            assert problem["title"]
            assert problem["practice_level"]
            assert problem["difficulty"]
            assert problem["difficulty_basis"]
            assert problem["recommendation_reason"]
            assert problem["learning_goals"]
            assert problem["verification_source"]
            assert problem["verified_at"]


def test_unreviewed_luogu_mappings_are_never_returned_to_students(monkeypatch):
    from app.lesson_content import VERIFIED_LUOGU_PROBLEMS

    monkeypatch.setitem(
        VERIFIED_LUOGU_PROBLEMS,
        "beginner.cpp.arrays.lesson-01",
        [
            {
                "problem_id": "P999999",
                "title": "unreviewed placeholder",
                "verification_status": "draft",
            }
        ],
    )

    lesson = get_lesson("beginner.cpp.arrays.lesson-01")

    assert lesson is not None
    assert lesson["luogu_problems"] == []


def test_luogu_mapping_catalog_has_unique_ids_and_known_lesson_references():
    from app.curriculum_catalog import STAGES
    from app.lesson_content import LESSONS, VERIFIED_LUOGU_PROBLEMS

    lesson_by_id = {lesson["id"]: lesson for lesson in LESSONS}
    published_lesson_ids = {lesson["id"] for lesson in LESSONS if lesson["status"] == "published"}
    valid_stage_ids = {stage["id"] for stage in STAGES}
    problem_ids = []

    for lesson_id, problems in VERIFIED_LUOGU_PROBLEMS.items():
        assert lesson_id in lesson_by_id
        assert lesson_id in published_lesson_ids
        lesson = lesson_by_id[lesson_id]
        assert lesson["stage"] in valid_stage_ids
        assert problems

        for problem in problems:
            problem_id = problem["problem_id"]
            problem_ids.append(problem_id)
            assert problem_id.startswith("P")
            assert problem_id[1:].isdigit()
            assert problem["url"] == f"https://www.luogu.com.cn/problem/{problem_id}"
            assert problem["verification_status"] == "verified"
            assert problem["title"].strip()
            assert problem["practice_level"].strip()
            assert problem["difficulty"].strip()
            assert problem["difficulty_basis"].strip()
            assert problem["recommendation_reason"].strip()
            assert problem["learning_goals"]
            assert problem["verification_source"].strip()
            assert problem["verified_at"].strip()

    assert len(problem_ids) == len(set(problem_ids))
