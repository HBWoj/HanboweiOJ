"""Beginner lesson on common mathematical functions in C++."""

MATH_FUNCTION_LESSONS = [
    {
        "id": "beginner.cpp.math_functions.lesson-01",
        "knowledge_point_id": "beginner.cpp.math_functions",
        "title": "常用数学函数：让计算更准确",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "使用绝对值、取整、平方根及常见数学函数。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用 int、long long 和 double 等基本数据类型。",
            "理解函数调用的基本形式，并能使用头文件。",
            "知道整数除法与浮点数除法的区别。",
        ],
        "objectives": [
            "知道常用数学函数主要通过 cmath 头文件提供。",
            "能使用 abs、sqrt、floor、ceil 和 round 完成基础计算。",
            "理解数学函数的参数类型、返回值及必要的类型转换。",
            "能区分向下取整、向上取整、四舍五入与整数截断。",
            "能检查函数定义域、精度、数据范围和输出格式。",
        ],
        "core_idea": "数学函数把常见数学操作封装成可调用的工具；正确使用它们不仅要记住函数名，还要理解输入范围、返回类型和精度。",
        "classroom_exercises": [
            "输入两个整数，使用 abs 计算它们差的绝对值。",
            "输入一个非负实数，分别输出它的 floor、ceil 和 round 结果，并比较差异。",
        ],
        "next_lesson": "分支结构：使用 if、else if 和 else 处理多种情况及多条执行语句。",
        "sections": [
            {
                "heading": "一、数学函数和 cmath 头文件",
                "paragraphs": [
                    "程序经常需要求绝对值、平方根、向下取整等结果。C++ 提供了现成的数学函数，不必每次都自己从头实现。",
                    "常用数学函数通常通过 #include <cmath> 引入。使用时可以写 std::sqrt(x)、std::floor(x) 等，明确指出函数来自标准命名空间。",
                    "函数调用的基本形式是 函数名(参数)。括号中放入要计算的数据，函数计算后返回一个结果。返回值可以赋给变量，也可以直接用于表达式。",
                ],
                "code": "#include <cmath>\n#include <iostream>\n\nint main() {\n    double x = 9.0;\n    double root = std::sqrt(x); // 求 x 的平方根\n    std::cout << root << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3",
            },
            {
                "heading": "二、绝对值 abs 与平方根 sqrt",
                "paragraphs": [
                    "绝对值表示一个数到 0 的距离。例如 abs(-7) 的结果是 7，abs(7) 的结果也是 7。整数和浮点数都可以求绝对值，使用时注意参数类型与所选重载。",
                    "sqrt(x) 用来求 x 的平方根。实数范围内，平方根的输入必须满足 x >= 0；负数不属于实数平方根的定义域。",
                    "sqrt 的结果可能不是整数，应使用 double 保存。不要把结果直接放进 int 后就认为小数部分仍然保留。",
                ],
                "code": "#include <cmath>\n#include <iostream>\n\nint main() {\n    int a = -12;\n    double b = 2.25;\n    std::cout << std::abs(a) << '\\n'; // 12\n    std::cout << std::sqrt(b) << '\\n'; // 1.5\n    return 0;\n}",
                "input": "",
                "output": "12\n1.5",
            },
            {
                "heading": "三、floor、ceil 和 round 的区别",
                "paragraphs": [
                    "floor(x) 表示向下取整，得到不大于 x 的最大整数值；ceil(x) 表示向上取整，得到不小于 x 的最小整数值；round(x) 表示舍入到最接近的整数，恰好处在中间时远离 0。",
                    "对正数 3.2，floor 是 3，ceil 是 4，round 是 3；对正数 3.8，三者分别是 3、4、4。",
                    "负数更容易出错：floor(-3.2) 是 -4，而不是 -3；ceil(-3.2) 是 -3。向下取整不是简单地删除小数部分。",
                    "这些函数返回浮点类型的结果。若要把结果作为整数使用，应在确认范围后再进行显式类型转换。",
                ],
                "code": "#include <cmath>\n#include <iostream>\n\nint main() {\n    double x = -3.2;\n    std::cout << std::floor(x) << '\\n'; // -4\n    std::cout << std::ceil(x) << '\\n';  // -3\n    std::cout << std::round(x) << '\\n'; // -3\n    return 0;\n}",
                "input": "",
                "output": "-4\n-3\n-3",
            },
            {
                "heading": "四、整数除法、浮点除法与精度",
                "paragraphs": [
                    "两个 int 相除会进行整数除法，小数部分被舍弃。例如 7 / 2 的结果是 3。若希望得到 3.5，应让至少一个操作数在除法前变成浮点数，例如 7.0 / 2 或 static_cast<double>(7) / 2。",
                    "浮点数采用有限精度表示，某些十进制小数不能被二进制浮点数精确保存。因此不要轻易使用 a == b 判断两个计算得到的浮点数是否完全相等。",
                    "在需要比较近似结果时，可以根据题目要求使用误差范围，例如判断 std::abs(a - b) < 1e-9。误差值应结合数据范围和题目精度要求确定，不能不加分析地固定套用。",
                    "输出小数位数可以使用 <iomanip> 中的 fixed 和 setprecision，但输出格式必须以题目要求为准。",
                ],
                "code": "#include <iomanip>\n#include <iostream>\n\nint main() {\n    int a = 7;\n    int b = 2;\n    double exact = static_cast<double>(a) / b; // 先转换再相除\n    std::cout << a / b << '\\n';\n    std::cout << std::fixed << std::setprecision(2) << exact << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3\n3.50",
            },
            {
                "heading": "五、综合例题：计算直角三角形斜边",
                "paragraphs": [
                    "题目：输入两个正数 a、b，表示直角三角形的两条直角边，输出斜边长度，保留两位小数。",
                    "根据勾股定理，斜边长度 c = sqrt(a*a + b*b)。由于输入和结果可能包含小数，使用 double 保存。",
                    "注意：本例假设输入范围足以保证平方和不会超出 double 的有效计算范围。真实题目中必须阅读数据范围；如果范围很大，要考虑数值稳定性和溢出风险。",
                    "setprecision(2) 配合 fixed 表示固定输出两位小数。不要忘记题目若要求其他格式，应按题意调整。",
                ],
                "code": "#include <cmath>\n#include <iomanip>\n#include <iostream>\n\nint main() {\n    double a, b;\n    std::cin >> a >> b;\n    double c = std::sqrt(a * a + b * b); // 勾股定理\n    std::cout << std::fixed << std::setprecision(2) << c << '\\n';\n    return 0;\n}",
                "input": "3 4",
                "output": "5.00",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "忘记包含 cmath 头文件或不清楚函数所属命名空间。",
                "why": "数学函数的声明由相应标准头文件提供。",
                "fix": "使用数学函数时检查 #include <cmath>，并优先写 std::sqrt、std::abs 等。",
            },
            {
                "mistake": "把 floor 当成直接删除小数部分。",
                "why": "负数向下取整会得到更小的整数，例如 floor(-3.2) 是 -4。",
                "fix": "同时用正数和负数测试 floor、ceil，先理解数轴方向。",
            },
            {
                "mistake": "把整数除法当成浮点数除法。",
                "why": "两个整数相除会舍弃小数部分。",
                "fix": "需要小数结果时，在除法之前把至少一个操作数转换成 double。",
            },
            {
                "mistake": "对负数求实数平方根，或没有检查输入范围。",
                "why": "实数平方根的定义域是非负数。",
                "fix": "根据题目约束确认参数范围；若范围不满足，应按题目要求处理。",
            },
            {
                "mistake": "认为浮点数可以精确表示所有十进制小数。",
                "why": "浮点数只有有限精度，部分十进制小数只能近似保存。",
                "fix": "按题目精度要求设计比较和输出，不随意用浮点数直接判等。",
            },
        ],
        "exercises": [
            {
                "id": "math-functions-ex1",
                "level": "基础",
                "prompt": "输入一个整数 x，输出它的绝对值。",
                "input": "-18",
                "output": "18",
                "hint": "包含 cmath，并使用 std::abs(x)。",
            },
            {
                "id": "math-functions-ex2",
                "level": "基础",
                "prompt": "输入一个非负实数 x，输出它的平方根，保留两位小数。",
                "input": "2.25",
                "output": "1.50",
                "hint": "使用 std::sqrt 和 fixed、setprecision(2)。",
            },
            {
                "id": "math-functions-ex3",
                "level": "提高一点",
                "prompt": "输入一个实数 x，依次输出 floor(x)、ceil(x) 和 round(x)，每个结果占一行。",
                "input": "-2.6",
                "output": "-3\n-2\n-3",
                "hint": "特别注意负数的向下取整与向上取整。",
            },
        ],
        "summary": [
            "常用数学函数通常通过 <cmath> 使用，并可写成 std::函数名(...)。",
            "abs 求绝对值，sqrt 求平方根，输入必须满足函数的定义域。",
            "floor 向下取整，ceil 向上取整，round 舍入到最近整数。",
            "整数除法会舍弃小数部分；需要小数结果时应先转换类型。",
            "浮点数有有限精度，比较和输出必须结合题目要求。",
        ],
        "mastery_check": [
            "我能正确引入 cmath 并调用 std::abs、std::sqrt。",
            "我能说清 floor、ceil、round 的区别。",
            "我知道负数的 floor 结果可能比直接删除小数部分更小。",
            "我能区分 7 / 2 和 7.0 / 2 的结果。",
            "我知道浮点数比较要考虑精度误差。",
            "我会根据题目要求设置输出精度，并检查函数输入范围。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课重点是函数含义、输入定义域、返回类型和浮点精度。题目尚未逐题核验前不填洛谷题号；涉及高精度数值计算和更复杂数学库的内容留待后续课程。",
    }
]
