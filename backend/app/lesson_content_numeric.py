"""Beginner lesson: common integer and numeric techniques."""

NUMERIC_LESSONS = [
    {
        "id": "beginner.algorithm.numeric.lesson-01",
        "knowledge_point_id": "beginner.algorithm.numeric",
        "title": "整数数值处理：拆位、取模与范围",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [14],
            "knowledge": "算法基础：使用整数除法、取余和范围分析处理数值问题。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解整数除法和取余运算。",
            "会使用循环和条件判断。",
            "知道 int 和 long long 的表示范围不同。",
        ],
        "objectives": [
            "能使用除以 10 和对 10 取余的方法逐位处理非负整数。",
            "理解整数除法和取余在数位拆分中的作用。",
            "能使用循环完成数位求和、数位计数等基础任务。",
            "能根据数据范围选择合适的整数类型。",
            "能识别中间乘法、加法和累计结果可能发生溢出的情况。",
        ],
        "core_idea": "整数问题常常可以利用整除和取余逐位处理：n % 10 得到个位，n / 10 去掉个位；同时要根据输入和中间结果的范围选择合适的数据类型。",
        "classroom_exercises": [
            "对整数 5832 反复进行取余和整除，依次写出得到的个位数字。",
            "比较 int 和 long long 的使用场景，说明为什么两个 int 相乘也可能需要先转换为 long long。",
        ],
        "next_lesson": "数论基础：学习最大公约数、最小公倍数和素数等整数性质。",
        "sections": [
            {
                "heading": "一、整除与取余",
                "paragraphs": [
                    "对于非负整数 n 和正整数 d，n / d 表示整数除法的商，n % d 表示余数。它们满足 n = (n / d) * d + n % d。",
                    "例如，5832 / 10 的结果是 583，5832 % 10 的结果是 2。除以 10 可以去掉最后一位，对 10 取余可以得到最后一位。",
                    "取余运算常用于判断奇偶、判断能否整除以及提取数字。使用时要确认除数不为 0；本课数位示例限定输入为非负整数。",
                ],
                "code": "",
            },
            {
                "heading": "二、逐位拆分一个整数",
                "paragraphs": [
                    "处理非负整数的十进制数位时，可以重复执行 digit = n % 10 得到最后一位，再执行 n /= 10 去掉最后一位。",
                    "当 n 大于 0 时继续循环；每次循环都会减少数字位数，最终 n 变成 0，循环结束。",
                    "如果输入 n 为 0，循环不会执行，但数位和应当是 0。这个特殊情况可以由 sum 初始为 0 的写法自然处理。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    long long n;\n    std::cin >> n;\n    long long sum = 0;\n    while (n > 0) {\n        int digit = static_cast<int>(n % 10);\n        sum += digit;\n        n /= 10;\n    }\n    std::cout << sum << '\\n';\n    return 0;\n}",
                "input": "5832",
                "output": "18",
            },
            {
                "heading": "三、常见数位任务",
                "paragraphs": [
                    "数位求和：每次取出最后一位 digit，把它加入 sum。循环结束后，sum 就是所有数位的和。",
                    "数位计数：每次取出一位就把 count 加 1。对于正整数，这样可以统计十进制位数；输入为 0 时要单独规定它有一位。",
                    "判断是否包含某个数字：每次取出 digit，与目标数字比较；找到后可以记录结果。不同任务可以共用同一个“取位—去位”的循环结构。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    long long n;\n    std::cin >> n;\n    int count = (n == 0 ? 1 : 0);\n    while (n > 0) {\n        ++count;\n        n /= 10;\n    }\n    std::cout << count << '\\n';\n    return 0;\n}",
                "input": "5832",
                "output": "4",
            },
            {
                "heading": "四、数据范围与整数溢出",
                "paragraphs": [
                    "选择数据类型时，不能只看输入数据本身，还要看计算过程中的中间结果。例如，两个较大的 int 相乘，结果可能超过 int 的范围。",
                    "若需要更大的整数范围，可以使用 long long。若表达式先以 int 完成乘法，再把结果赋给 long long，溢出已经发生；需要在运算前把至少一个操作数转换为 long long。",
                    "即使使用 long long，也要结合题目给出的最大值、操作次数和乘法规模进行估算。更宽的数据类型不是无限大的。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    long long product = static_cast<long long>(a) * b;\n    std::cout << product << '\\n';\n    return 0;\n}",
                "input": "50000 50000",
                "output": "2500000000",
            },
            {
                "heading": "五、建立数值计算的检查习惯",
                "paragraphs": [
                    "读题时先标出输入范围、输出范围和中间计算可能达到的最大值。特别注意乘法、累加和多次操作后的结果。",
                    "使用除法和取余时，要确认除数不为 0，并理解负数除法和取余规则可能与非负数示例不同。本课逐位拆分只讨论非负整数。",
                    "测试时可以检查 0、个位数、多位数、连续 0、最大允许输入等情况。对数位算法来说，像 1000、9090 这样的数字能帮助发现漏掉 0 位的问题。",
                ],
                "code": "",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "忘记 n 为 0 时的特殊情况。",
                "why": "while (n > 0) 对 n 等于 0 不会执行，数位计数等任务需要把 0 视为一位。",
                "fix": "根据题意处理 0；数位和可以初始化为 0，数位计数则可以在 n==0 时初始化为 1。",
            },
            {
                "mistake": "提取数位时把 / 10 和 % 10 的作用弄反。",
                "why": "取余得到最后一位，整数除法去掉最后一位。",
                "fix": "记住 digit = n % 10，随后 n /= 10，并用 5832 手工演示。",
            },
            {
                "mistake": "没有限定数位拆分的输入范围。",
                "why": "负数的除法和取余行为需要单独考虑，不能直接套用非负数的逐位循环。",
                "fix": "先根据题意确认输入是否非负；若允许负数，要明确处理符号和最小整数边界。",
            },
            {
                "mistake": "认为把 int 结果赋给 long long 就能避免之前的溢出。",
                "why": "如果乘法先以 int 完成，溢出会在赋值前发生。",
                "fix": "在乘法前转换操作数，例如 static_cast<long long>(a) * b。",
            },
            {
                "mistake": "只检查输入值范围，不检查累计和或乘积的范围。",
                "why": "中间结果可能比每个输入值大很多。",
                "fix": "估算最大中间结果，再决定使用 int 还是 long long。",
            },
        ],
        "exercises": [
            {
                "id": "numeric-ex1",
                "level": "基础",
                "prompt": "输入一个非负整数 n，输出它的个位数字。",
                "input": "5832",
                "output": "2",
                "hint": "使用 n % 10。",
            },
            {
                "id": "numeric-ex2",
                "level": "基础",
                "prompt": "输入一个非负整数 n，输出它的十进制数位和。",
                "input": "5832",
                "output": "18",
                "hint": "反复取 n % 10 并累加，再执行 n /= 10。",
            },
            {
                "id": "numeric-ex3",
                "level": "提高一点",
                "prompt": "输入两个 int 范围内的整数 a 和 b，输出它们的乘积。请确保乘法在 long long 类型中进行。",
                "input": "50000 50000",
                "output": "2500000000",
                "hint": "在乘法前转换一个操作数，而不是乘完以后再转换。",
            },
        ],
        "summary": [
            "对非负整数 n，n % 10 得到个位，n / 10 去掉个位。",
            "重复取位和去位，可以完成数位求和、数位计数和数字查找。",
            "数位循环要考虑 n 为 0 的情况，并明确是否允许负数。",
            "数据类型选择要检查输入值和中间结果的范围。",
            "若 int 乘法可能溢出，应在运算前转换为 long long。",
        ],
        "mastery_check": [
            "我能解释整数除法和取余的关系。",
            "我能用 % 10 和 / 10 逐位处理非负整数。",
            "我能编写数位求和和数位计数程序。",
            "我会处理 n 为 0 的特殊情况。",
            "我能识别乘法和累计计算中的溢出风险。",
            "我知道需要在可能溢出的运算前进行类型转换。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课数位拆分示例明确限定非负整数，避免把负数取余规则混入入门内容。题目尚未逐题核验前不绑定洛谷题号；数论中的 GCD、LCM 和素数判断安排在后续专题。",
    }
]
