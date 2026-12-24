"""First reviewed-ready lesson content for the NOI beginner curriculum."""

from copy import deepcopy

from app.lesson_content_algebra_geometry import ALGEBRA_GEOMETRY_LESSONS
from app.lesson_content_arrays import ARRAY_LESSONS
from app.lesson_content_ascii import ASCII_LESSONS
from app.lesson_content_basic_types import BASIC_TYPE_LESSONS
from app.lesson_content_binary_search import BINARY_SEARCH_LESSONS
from app.lesson_content_binary_tree import BINARY_TREE_LESSONS
from app.lesson_content_bits_bytes import BITS_BYTES_LESSONS
from app.lesson_content_bitwise import BITWISE_LESSONS
from app.lesson_content_branches import BRANCH_LESSONS
from app.lesson_content_brute_force import BRUTE_FORCE_LESSONS
from app.lesson_content_build_debug import BUILD_DEBUG_LESSONS
from app.lesson_content_char_arrays import CHAR_ARRAY_LESSONS
from app.lesson_content_combinatorics import COMBINATORICS_LESSONS
from app.lesson_content_complexity import COMPLEXITY_LESSONS
from app.lesson_content_computer_architecture import COMPUTER_ARCHITECTURE_LESSONS
from app.lesson_content_computer_history import COMPUTER_HISTORY_LESSONS
from app.lesson_content_conditional import CONDITIONAL_LESSONS
from app.lesson_content_dfs_bfs import GRAPH_TRAVERSAL_LESSONS
from app.lesson_content_difference import DIFFERENCE_LESSONS
from app.lesson_content_divide_conquer import DIVIDE_CONQUER_LESSONS
from app.lesson_content_doubling import DOUBLING_LESSONS
from app.lesson_content_dp_intro import DP_INTRO_LESSONS
from app.lesson_content_dp_one_dimensional import DP_ONE_DIMENSIONAL_LESSONS
from app.lesson_content_file_management import FILE_MANAGEMENT_LESSONS
from app.lesson_content_files import FILE_IO_LESSONS
from app.lesson_content_flood_fill import FLOOD_FILL_LESSONS
from app.lesson_content_floor_mod import FLOOR_MOD_LESSONS
from app.lesson_content_flowcharts import FLOWCHART_LESSONS
from app.lesson_content_functions import FUNCTION_LESSONS
from app.lesson_content_gcd import GCD_LESSONS
from app.lesson_content_gpp import GPP_LESSONS
from app.lesson_content_graphs import GRAPH_LESSONS
from app.lesson_content_greedy import GREEDY_LESSONS
from app.lesson_content_headers import HEADER_NAMESPACE_LESSONS
from app.lesson_content_high_precision import HIGH_PRECISION_LESSONS
from app.lesson_content_ide import IDE_LESSONS
from app.lesson_content_identifiers import IDENTIFIER_LESSONS
from app.lesson_content_increment import INCREMENT_LESSONS
from app.lesson_content_intermediate_associative_stl import INTERMEDIATE_ASSOCIATIVE_STL_LESSONS
from app.lesson_content_intermediate_balanced_trees import INTERMEDIATE_BALANCED_TREE_LESSONS
from app.lesson_content_intermediate_deque_priority_queue import (
    INTERMEDIATE_DEQUE_PRIORITY_QUEUE_LESSONS,
)
from app.lesson_content_intermediate_dp_optimization import (
    INTERMEDIATE_DP_OPTIMIZATION_LESSONS,
)
from app.lesson_content_intermediate_dsu import INTERMEDIATE_DSU_LESSONS
from app.lesson_content_intermediate_graph_connectivity import (
    INTERMEDIATE_GRAPH_CONNECTIVITY_LESSONS,
)
from app.lesson_content_intermediate_kmp import INTERMEDIATE_KMP_LESSONS
from app.lesson_content_intermediate_linear_algebra import (
    INTERMEDIATE_LINEAR_ALGEBRA_LESSONS,
)
from app.lesson_content_intermediate_manacher import INTERMEDIATE_MANACHER_LESSONS
from app.lesson_content_intermediate_monotonic_queue import INTERMEDIATE_MONOTONIC_QUEUE_LESSONS
from app.lesson_content_intermediate_mst import INTERMEDIATE_MST_LESSONS
from app.lesson_content_intermediate_priority_queue_heap import (
    INTERMEDIATE_PRIORITY_QUEUE_HEAP_LESSONS,
)
from app.lesson_content_intermediate_probability import (
    INTERMEDIATE_PROBABILITY_LESSONS,
)
from app.lesson_content_intermediate_segment_tree import INTERMEDIATE_SEGMENT_TREE_LESSONS
from app.lesson_content_intermediate_shortest_paths import (
    INTERMEDIATE_SHORTEST_PATHS_LESSONS,
)
from app.lesson_content_intermediate_sparse_table import INTERMEDIATE_SPARSE_TABLE_LESSONS
from app.lesson_content_intermediate_stl_iterators import INTERMEDIATE_STL_ITERATOR_LESSONS
from app.lesson_content_intermediate_trie import INTERMEDIATE_TRIE_LESSONS
from app.lesson_content_interval_dp import INTERVAL_DP_LESSONS
from app.lesson_content_knapsack import KNAPSACK_LESSONS
from app.lesson_content_linked_list import LINKED_LIST_LESSONS
from app.lesson_content_loops import LOOP_LESSONS
from app.lesson_content_math_functions import MATH_FUNCTION_LESSONS
from app.lesson_content_multidimensional_arrays import MULTIDIMENSIONAL_ARRAY_LESSONS
from app.lesson_content_nested_loops import NESTED_LOOP_LESSONS
from app.lesson_content_networks import NETWORK_LESSONS
from app.lesson_content_noi_history import NOI_HISTORY_LESSONS
from app.lesson_content_noi_oop import NOI_OBJECT_ORIENTED_PROGRAMMING_LESSONS
from app.lesson_content_number_systems import NUMBER_SYSTEM_LESSONS
from app.lesson_content_number_theory import NUMBER_THEORY_LESSONS
from app.lesson_content_numeric import NUMERIC_LESSONS
from app.lesson_content_operating_systems import OPERATING_SYSTEM_LESSONS
from app.lesson_content_operators import OPERATOR_LESSONS
from app.lesson_content_parameters import PARAMETER_LESSONS
from app.lesson_content_pascal import PASCAL_LESSONS
from app.lesson_content_pointers import POINTER_LESSONS
from app.lesson_content_prefix_sum import PREFIX_SUM_LESSONS
from app.lesson_content_program_design import PROGRAM_DESIGN_LESSONS
from app.lesson_content_queue import QUEUE_LESSONS
from app.lesson_content_recursion import RECURSION_LESSONS
from app.lesson_content_references import REFERENCE_LESSONS
from app.lesson_content_scope import SCOPE_LESSONS
from app.lesson_content_sieve import SIEVE_LESSONS
from app.lesson_content_simulation import SIMULATION_LESSONS
from app.lesson_content_sorting import SORTING_LESSONS
from app.lesson_content_special_trees import SPECIAL_TREE_LESSONS
from app.lesson_content_stack import STACK_LESSONS
from app.lesson_content_stl_basics import STL_BASICS_LESSONS
from app.lesson_content_stl_containers import STL_CONTAINER_LESSONS
from app.lesson_content_string import STRING_LESSONS
from app.lesson_content_struct import STRUCT_LESSONS
from app.lesson_content_toolchain import TOOLCHAIN_LESSONS
from app.lesson_content_tree_traversal import TREE_TRAVERSAL_LESSONS
from app.lesson_content_union import UNION_LESSONS
from app.lesson_content_variables import VARIABLE_LESSONS
from app.lesson_problem_mappings import VERIFIED_LUOGU_PROBLEMS

LESSONS = (
    COMPUTER_ARCHITECTURE_LESSONS
    + OPERATING_SYSTEM_LESSONS
    + NETWORK_LESSONS
    + COMPUTER_HISTORY_LESSONS
    + NOI_HISTORY_LESSONS
    + BITS_BYTES_LESSONS
    + TOOLCHAIN_LESSONS
    + FILE_MANAGEMENT_LESSONS
    + IDE_LESSONS
    + GPP_LESSONS
    + [
        {
            "id": "beginner.cpp.input_output.lesson-01",
            "knowledge_point_id": "beginner.cpp.input_output",
            "title": "C++ 的输入与输出",
            "stage": "beginner",
            "difficulty": 1,
            "duration_minutes": 45,
            "source": {
                "syllabus": "CCF-NOI-2025",
                "printed_pages": [10],
                "knowledge": "C++程序设计：程序基本语句中的 cin、scanf、cout、printf 等输入输出语句。",
            },
            "status": "published",
            "version": 1,
            "audience": "小学高年级及零基础初学者",
            "prerequisites": [
                "认识 C++ 程序由代码组成。",
                "知道程序需要编译后才能运行。",
            ],
            "objectives": [
                "知道输入是把数据交给程序，输出是让程序显示结果。",
                "能使用 cin 读取整数，使用 cout 输出文字和变量。",
                "了解 scanf 和 printf 的基本格式化输入输出写法，并能正确匹配格式说明符。",
                "能根据题目给出的输入格式读取数据，并按要求输出结果。",
                "养成不随意增加提示语、空格和多余文字的习惯。",
            ],
            "core_idea": "输入把数据交给程序，输出把处理结果交给评测系统或使用者；竞赛程序必须按题目规定读取和输出。",
            "classroom_exercises": [
                "不看示例，写出读取两个整数并输出它们乘积的程序。",
                "把两个输入数分别放在同一行和不同行，验证 cin 都能正确读取。",
            ],
            "next_lesson": "标识符与表达式：学习变量名、关键字、常量、表达式及运算优先级。",
            "sections": [
                {
                    "heading": "一、先理解输入和输出",
                    "paragraphs": [
                        "把程序想象成一台会按照步骤工作的机器。输入是把原材料交给机器，处理是机器内部的计算，输出是机器交出的结果。",
                        "例如，题目给出两个整数 3 和 5，要求计算它们的和。程序先读入 3 和 5，再计算 3+5，最后输出 8。",
                        "在信息学竞赛中，输入和输出通常通过标准输入、标准输出完成。题目会明确告诉我们输入几项数据、每项数据是什么，以及结果应该怎样输出。",
                    ],
                },
                {
                    "heading": "二、使用 cin 读取数据",
                    "paragraphs": [
                        "cin 是 C++ 提供的标准输入流对象。使用它读取数据时，通常写成 cin >> 变量名;。",
                        "符号 >> 表示把输入的数据放进右边的变量。输入数据之间通常用空格或换行分隔，读取整数时这两种分隔方式都可以。",
                        "变量必须先定义，才能接收输入。变量类型要与题目数据范围相匹配。",
                    ],
                    "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int age;              // 定义一个整数变量\n    cin >> age;           // 读取一个整数，保存到 age\n    cout << age << '\\n';    // 输出 age 的值并换行\n    return 0;\n}",
                    "code_note": "示例中的换行写法在实际 C++ 代码中是 cout << age << '\\n';。代码区展示时请保留字符常量中的反斜杠。",
                },
                {
                    "heading": "三、使用 cout 输出结果",
                    "paragraphs": [
                        "cout 是 C++ 的标准输出流对象。使用 << 把要显示的内容送到输出位置。",
                        '输出文字时要用英文双引号括起来；输出变量时直接写变量名，不要加引号。比如 cout << "age" 输出的是单词 age，而 cout << age 输出的是变量里保存的数值。',
                        "endl 可以换行；\\n 也可以表示换行。竞赛程序通常使用 \\n，写法简洁。",
                    ],
                    "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int a = 3;\n    int b = 5;\n    cout << a + b << '\\n';  // 输出计算结果 8\n    cout << \"Hello C++\" << '\\n';  // 输出一行文字\n    return 0;\n}",
                },
                {
                    "heading": "四、使用 scanf 和 printf",
                    "paragraphs": [
                        "C++ 程序也可以使用 scanf 和 printf 进行格式化输入输出。它们来自 C 标准输入输出库，使用前需要包含 <cstdio> 头文件。",
                        'scanf 读取普通变量时，通常需要在变量名前写 &，表示把变量的地址交给函数，让函数把读到的数据保存进去。例如 scanf("%d", &n) 读取一个 int。',
                        '格式说明符要与变量类型匹配：int 常用 %d；long long 常用 %lld；scanf 读取 double 使用 %lf。printf 输出 double 时使用 %f，例如 printf("%.2f", x) 表示保留两位小数。',
                        "scanf 和 printf 是另一种输入输出风格。初学时建议一个程序统一使用 cin/cout 或 scanf/printf；如果关闭了 C 与 C++ 标准流同步，不要再混合使用两套输入输出方式。",
                    ],
                    "code": '#include <cstdio>\n\nint main() {\n    int n;\n    double x;\n    if (std::scanf("%d %lf", &n, &x) != 2) {\n        return 0;\n    }\n    std::printf("%d %.2f\\n", n, x);\n    return 0;\n}',
                    "input": "7 3.14159",
                    "output": "7 3.14",
                },
                {
                    "heading": "五、完整例题：计算两个整数的和",
                    "paragraphs": [
                        "题目：输入两个整数 a 和 b，输出它们的和。",
                        "分析：需要两个整数变量保存输入；使用 cin 读取两个数；用 a+b 计算；最后用 cout 输出结果。",
                        "注意：输入语句 cin >> a >> b; 可以连续读取两个数据。即使两个数分别写在两行，程序也能正确读取。",
                    ],
                    "input": "3 5",
                    "output": "8",
                    "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int a, b;                 // 定义两个整数变量\n    cin >> a >> b;            // 依次读取两个整数\n    cout << a + b << '\\n';  // 输出它们的和\n    return 0;                 // 程序正常结束\n}",
                },
                {
                    "heading": "六、竞赛输出格式要特别认真",
                    "paragraphs": [
                        "在线评测会比较程序输出与标准答案。题目要求输出一个数字，就只输出这个数字，不要额外输出“请输入两个数”或“答案是”等提示语。",
                        "题目要求每个结果占一行，就要正确换行。不要多输出无关空格、解释文字或调试信息。",
                        "读题时用笔标出输入项、输出项、数据范围和格式要求，写完后用样例亲自检查。",
                    ],
                },
            ],
            "common_mistakes": [
                {
                    "mistake": "把变量名放进双引号里输出。",
                    "why": "双引号表示普通文字，不表示变量。",
                    "fix": '输出变量写 cout << age;；输出单词 age 才写 cout << "age";。',
                },
                {
                    "mistake": "忘记在输入输出语句末尾写分号。",
                    "why": "分号表示一条 C++ 语句结束。",
                    "fix": "检查每条语句结尾，尤其是 cin 和 cout 语句。",
                },
                {
                    "mistake": "在竞赛答案前面添加提示文字。",
                    "why": "评测要求输出内容与题目格式一致，多余文字会导致答案错误。",
                    "fix": "严格按照题目输出要求作答。",
                },
                {
                    "mistake": "使用 scanf 时忘记在普通变量名前写 &，或格式说明符与类型不匹配。",
                    "why": "scanf 需要通过变量地址保存输入；格式说明符决定函数按什么类型读取数据。",
                    "fix": '对 int 使用 scanf("%d", &n)，对 double 使用 scanf("%lf", &x)，并检查返回的成功读取项数。',
                },
                {
                    "mistake": "把两个输入数据当成必须分两行输入。",
                    "why": "cin 会自动跳过常见空白字符，空格和换行都可以分隔整数。",
                    "fix": "按题目读取顺序写 cin >> a >> b;。",
                },
            ],
            "exercises": [
                {
                    "id": "lesson01-ex1",
                    "level": "基础",
                    "prompt": "输入一个整数 n，原样输出 n。",
                    "input": "2026",
                    "output": "2026",
                    "hint": "定义一个 int 变量，用 cin 读入，再用 cout 输出。",
                },
                {
                    "id": "lesson01-ex2",
                    "level": "基础",
                    "prompt": "输入两个整数，输出它们的和。",
                    "input": "12 30",
                    "output": "42",
                    "hint": "先读取两个变量，再输出两个变量相加的结果。",
                },
                {
                    "id": "lesson01-ex3",
                    "level": "提高一点",
                    "prompt": "输入长方形的长和宽（均为整数），输出长方形的面积。",
                    "input": "7 4",
                    "output": "28",
                    "hint": "面积等于长乘宽；先确认题目给出的数据范围，再选择合适的整数类型。",
                },
            ],
            "summary": [
                "cin 用来读取输入，常见写法是 cin >> 变量;",
                "cout 用来输出内容，常见写法是 cout << 内容;",
                "scanf 和 printf 可以进行格式化输入输出，使用时必须匹配格式说明符与数据类型。",
                "多个数据可以连续读取，空格和换行都能分隔数据。",
                "竞赛输出必须严格符合题目要求，不添加多余提示语。",
            ],
            "mastery_check": [
                "我能说清楚输入、处理、输出分别是什么意思。",
                "我能独立写出 cin >> a >> b;。",
                "我能区分输出变量和输出带引号的文字。",
                "我知道 scanf 读取普通变量时通常需要传入变量地址，并能匹配常见格式说明符。",
                "我能根据题目要求输出正确结果，不添加多余文字。",
            ],
            "luogu_problems": [],
            "teacher_note": "首发内容未绑定洛谷题号，避免在题目未核验前提供错误题号。教师可在题库中审核匹配题后再补充。",
        }
    ]
)


# Keep the learner-facing sequence aligned with prerequisite progression:
# input/output -> identifiers/expressions -> variables/constants -> types
# -> headers/namespaces -> build/run/debug.
LESSONS.extend(IDENTIFIER_LESSONS)
LESSONS.extend(VARIABLE_LESSONS)
LESSONS.extend(BASIC_TYPE_LESSONS)
LESSONS.extend(HEADER_NAMESPACE_LESSONS)
LESSONS.extend(BUILD_DEBUG_LESSONS)
LESSONS.extend(OPERATOR_LESSONS)
LESSONS.extend(INCREMENT_LESSONS)
LESSONS.extend(CONDITIONAL_LESSONS)
LESSONS.extend(BITWISE_LESSONS)
LESSONS.extend(MATH_FUNCTION_LESSONS)
LESSONS.extend(BRANCH_LESSONS)
LESSONS.extend(LOOP_LESSONS)
LESSONS.extend(NESTED_LOOP_LESSONS)
LESSONS.extend(PROGRAM_DESIGN_LESSONS)
LESSONS.extend(FLOWCHART_LESSONS)
LESSONS.extend(ARRAY_LESSONS)
LESSONS.extend(MULTIDIMENSIONAL_ARRAY_LESSONS)
LESSONS.extend(CHAR_ARRAY_LESSONS)
LESSONS.extend(STRING_LESSONS)
LESSONS.extend(FUNCTION_LESSONS)
LESSONS.extend(PARAMETER_LESSONS)
LESSONS.extend(SCOPE_LESSONS)
LESSONS.extend(RECURSION_LESSONS)
LESSONS.extend(STRUCT_LESSONS)
LESSONS.extend(UNION_LESSONS)
LESSONS.extend(POINTER_LESSONS)
LESSONS.extend(REFERENCE_LESSONS)
LESSONS.extend(FILE_IO_LESSONS)
LESSONS.extend(STL_BASICS_LESSONS)
LESSONS.extend(STL_CONTAINER_LESSONS)
LESSONS.extend(LINKED_LIST_LESSONS)
LESSONS.extend(STACK_LESSONS)
LESSONS.extend(QUEUE_LESSONS)
LESSONS.extend(BINARY_TREE_LESSONS)
LESSONS.extend(TREE_TRAVERSAL_LESSONS)
LESSONS.extend(SPECIAL_TREE_LESSONS)
LESSONS.extend(GRAPH_LESSONS)
LESSONS.extend(GRAPH_TRAVERSAL_LESSONS)
LESSONS.extend(FLOOD_FILL_LESSONS)
LESSONS.extend(DP_INTRO_LESSONS)
LESSONS.extend(DP_ONE_DIMENSIONAL_LESSONS)
LESSONS.extend(KNAPSACK_LESSONS)
LESSONS.extend(INTERVAL_DP_LESSONS)
LESSONS.extend(COMPLEXITY_LESSONS)
LESSONS.extend(BRUTE_FORCE_LESSONS)
LESSONS.extend(SIMULATION_LESSONS)
LESSONS.extend(SORTING_LESSONS)
LESSONS.extend(GREEDY_LESSONS)
LESSONS.extend(DIVIDE_CONQUER_LESSONS)
LESSONS.extend(BINARY_SEARCH_LESSONS)
LESSONS.extend(DOUBLING_LESSONS)
LESSONS.extend(PREFIX_SUM_LESSONS)
LESSONS.extend(DIFFERENCE_LESSONS)
LESSONS.extend(NUMERIC_LESSONS)
LESSONS.extend(HIGH_PRECISION_LESSONS)
LESSONS.extend(NUMBER_SYSTEM_LESSONS)
LESSONS.extend(ALGEBRA_GEOMETRY_LESSONS)
LESSONS.extend(NUMBER_THEORY_LESSONS)
LESSONS.extend(FLOOR_MOD_LESSONS)
LESSONS.extend(GCD_LESSONS)
LESSONS.extend(SIEVE_LESSONS)
LESSONS.extend(COMBINATORICS_LESSONS)
LESSONS.extend(PASCAL_LESSONS)
LESSONS.extend(ASCII_LESSONS)
LESSONS.extend(NOI_OBJECT_ORIENTED_PROGRAMMING_LESSONS)
LESSONS.extend(INTERMEDIATE_STL_ITERATOR_LESSONS)
LESSONS.extend(INTERMEDIATE_ASSOCIATIVE_STL_LESSONS)
LESSONS.extend(INTERMEDIATE_DEQUE_PRIORITY_QUEUE_LESSONS)
LESSONS.extend(INTERMEDIATE_MONOTONIC_QUEUE_LESSONS)
LESSONS.extend(INTERMEDIATE_PRIORITY_QUEUE_HEAP_LESSONS)
LESSONS.extend(INTERMEDIATE_SPARSE_TABLE_LESSONS)
LESSONS.extend(INTERMEDIATE_DSU_LESSONS)
LESSONS.extend(INTERMEDIATE_SEGMENT_TREE_LESSONS)
LESSONS.extend(INTERMEDIATE_TRIE_LESSONS)
LESSONS.extend(INTERMEDIATE_BALANCED_TREE_LESSONS)
LESSONS.extend(INTERMEDIATE_GRAPH_CONNECTIVITY_LESSONS)
LESSONS.extend(INTERMEDIATE_SHORTEST_PATHS_LESSONS)
LESSONS.extend(INTERMEDIATE_MST_LESSONS)
LESSONS.extend(INTERMEDIATE_KMP_LESSONS)
LESSONS.extend(INTERMEDIATE_MANACHER_LESSONS)
LESSONS.extend(INTERMEDIATE_DP_OPTIMIZATION_LESSONS)
LESSONS.extend(INTERMEDIATE_LINEAR_ALGEBRA_LESSONS)
LESSONS.extend(INTERMEDIATE_PROBABILITY_LESSONS)


def list_lessons(stage: str | None = None) -> list[dict]:
    """Return published lesson summaries only."""
    lessons = [lesson for lesson in LESSONS if lesson["status"] == "published"]
    if stage is not None:
        lessons = [lesson for lesson in lessons if lesson["stage"] == stage]
    return [
        {
            "id": lesson["id"],
            "knowledge_point_id": lesson["knowledge_point_id"],
            "title": lesson["title"],
            "stage": lesson["stage"],
            "difficulty": lesson["difficulty"],
            "duration_minutes": lesson["duration_minutes"],
            "version": lesson["version"],
        }
        for lesson in lessons
    ]


def get_lesson(lesson_id: str) -> dict | None:
    """Return a detached published lesson with same-stage navigation."""
    published = [lesson for lesson in LESSONS if lesson["status"] == "published"]
    for lesson in published:
        if lesson["id"] != lesson_id:
            continue

        result = deepcopy(lesson)
        result["luogu_problems"] = deepcopy(
            [
                problem
                for problem in VERIFIED_LUOGU_PROBLEMS.get(lesson_id, [])
                if problem.get("verification_status") == "verified"
            ]
        )
        stage_lessons = [item for item in published if item["stage"] == lesson["stage"]]
        stage_index = next(
            position for position, item in enumerate(stage_lessons) if item["id"] == lesson_id
        )
        result["previous_lesson_id"] = (
            stage_lessons[stage_index - 1]["id"] if stage_index > 0 else None
        )
        result["next_lesson_id"] = (
            stage_lessons[stage_index + 1]["id"] if stage_index + 1 < len(stage_lessons) else None
        )
        return result
    return None
