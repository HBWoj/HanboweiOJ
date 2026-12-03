"""Beginner lesson on if/else branching."""

BRANCH_LESSONS = [
    {
        "id": "beginner.cpp.branches.lesson-01",
        "knowledge_point_id": "beginner.cpp.branches",
        "title": "分支结构：让程序根据条件作选择",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "使用 if、switch 和多层条件完成判断。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解 bool、比较运算符和逻辑运算符。",
            "会使用 cin、cout 和基本变量。",
            "理解条件运算符的简单二选一用途，但不要求用它替代分支语句。",
        ],
        "objectives": [
            "理解顺序执行与条件分支执行的区别。",
            "能使用 if 和 if...else 处理单条件与二选一情况。",
            "能使用 else if 处理多个互斥区间。",
            "能使用嵌套 if，并通过合理结构避免不必要的嵌套。",
            "理解 switch、case、break 和 default 的基本用途。",
            "能检查边界、条件覆盖和分支遗漏。",
        ],
        "core_idea": "分支结构让程序先判断条件，再选择需要执行的语句。条件为真走对应分支，为假则检查后续分支或执行 else。",
        "classroom_exercises": [
            "输入整数，判断它是正数、负数还是零。",
            "输入分数，按题目给出的区间输出等级，并重点测试每个区间的边界。",
        ],
        "next_lesson": "循环结构：使用 for、while 和 do-while 重复执行一组语句。",
        "sections": [
            {
                "heading": "一、if：条件成立才执行",
                "paragraphs": [
                    "程序默认按照语句出现的顺序执行。遇到 if 时，会先计算括号里的条件；条件为真就执行后面的语句块，条件为假就跳过。",
                    "基本形式是 if (条件) { 语句; }。条件通常是比较表达式或逻辑表达式，结果为 true 或 false。",
                    "花括号可以把多条语句组成一个语句块。即使只有一条语句，初学时也建议保留花括号，减少以后修改时出错。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int age;\n    std::cin >> age;\n    if (age >= 12) { // 条件成立时执行语句块\n        std::cout << \"可以参加\" << '\\n';\n    }\n    return 0;\n}",
                "input": "13",
                "output": "可以参加",
            },
            {
                "heading": "二、if...else：在两个分支中选择",
                "paragraphs": [
                    "当条件成立和不成立时都需要执行不同操作，可以使用 if...else。if 分支处理条件为真的情况，else 分支处理条件为假的情况。",
                    "两个分支只会执行其中一个，不会同时执行。else 不需要再写条件，因为它表示前面的 if 条件不成立。",
                    "例如判断奇偶：n % 2 == 0 成立就输出 Even，否则输出 Odd。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    if (n % 2 == 0) {\n        std::cout << \"Even\" << '\\n';\n    } else {\n        std::cout << \"Odd\" << '\\n';\n    }\n    return 0;\n}",
                "input": "17",
                "output": "Odd",
            },
            {
                "heading": "三、else if：处理多种情况",
                "paragraphs": [
                    "如果需要判断三种或更多情况，可以把多个条件按顺序写成 if、else if、else。",
                    "程序从上到下检查条件，遇到第一个成立的分支就执行它，然后跳过后面的分支。因此，条件顺序会影响结果。",
                    "例如分数等级可以先判断 90 分及以上，再判断 80 分及以上，最后处理其他情况。要根据题目数据范围补全边界。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int score;\n    std::cin >> score;\n    if (score >= 90) {\n        std::cout << \"A\" << '\\n';\n    } else if (score >= 80) {\n        std::cout << \"B\" << '\\n';\n    } else if (score >= 60) {\n        std::cout << \"C\" << '\\n';\n    } else {\n        std::cout << \"D\" << '\\n';\n    }\n    return 0;\n}",
                "input": "85",
                "output": "B",
            },
            {
                "heading": "四、嵌套 if 与条件覆盖",
                "paragraphs": [
                    "一个 if 语句块里面还可以放另一个 if，这叫嵌套 if。它适合表达先满足一个大条件，再检查更具体条件的情况。",
                    "不过，嵌套太深会让程序难读。很多时候可以把两个条件用 && 连接，或者用 else if 写得更清楚。",
                    "设计分支时要逐项检查：所有可能输入是否都能进入某个分支？条件是否重叠？边界值是否被遗漏？",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int age, score;\n    std::cin >> age >> score;\n    if (age >= 10) {\n        if (score >= 60) {\n            std::cout << \"通过\" << '\\n';\n        } else {\n            std::cout << \"需要补习\" << '\\n';\n        }\n    } else {\n        std::cout << \"年龄不符合\" << '\\n';\n    }\n    return 0;\n}",
                "input": "12 75",
                "output": "通过",
            },
            {
                "heading": "五、switch：适合固定值的多路选择",
                "paragraphs": [
                    "switch 可以根据一个整数、字符或枚举表达式的值，在多个固定选项中选择。每个选项用 case 标记。",
                    "通常每个 case 语句块末尾需要 break，表示结束 switch；如果漏写 break，程序可能继续执行后面的 case，这叫贯穿执行。",
                    "default 用来处理没有匹配任何 case 的情况。switch 不适合直接判断 score >= 90 这样的范围条件，这类判断使用 if...else 更自然。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int day;\n    std::cin >> day;\n    switch (day) {\n        case 1:\n            std::cout << \"Monday\" << '\\n';\n            break;\n        case 2:\n            std::cout << \"Tuesday\" << '\\n';\n            break;\n        default:\n            std::cout << \"Other day\" << '\\n';\n            break;\n    }\n    return 0;\n}",
                "input": "2",
                "output": "Tuesday",
            },
            {
                "heading": "六、分支程序的检查方法",
                "paragraphs": [
                    "先把题目中的情况列成清单，再为每种情况安排一个分支。写完后检查是否有情况没有被处理。",
                    "对于区间题，特别检查最小值、最大值、区间交界处，以及交界值前后相邻的整数。",
                    "注意 if 后面的条件要写成完整的比较表达式。不要把数学中的连续不等式直接照搬成 C++ 条件。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把 if (x = 5) 写成判断 x 是否等于 5。",
                "why": "= 是赋值，== 才是比较是否相等。",
                "fix": "判断相等时写 x == 5，并开启编译器警告检查可疑代码。",
            },
            {
                "mistake": "在 else 后面再写条件。",
                "why": "else 表示前面条件均不成立；需要新条件时使用 else if。",
                "fix": "多个互斥条件按 if...else if...else 排列。",
            },
            {
                "mistake": "多个区间条件顺序不合理，导致后面的分支永远无法执行。",
                "why": "程序从上到下检查，先匹配的分支会截住后续情况。",
                "fix": "优先检查范围较窄或门槛较高的条件，并用样例逐段验证。",
            },
            {
                "mistake": "忘记 switch 中的 break。",
                "why": "没有 break 时，执行可能继续进入后面的 case。",
                "fix": "每个不需要贯穿的 case 末尾都写 break。",
            },
            {
                "mistake": "用 switch 判断大小区间。",
                "why": "case 匹配固定值，不是用于判断大小关系的范围。",
                "fix": "区间和复合条件使用 if...else if。",
            },
            {
                "mistake": "只测试普通值，不测试分支边界。",
                "why": "错误常出现在等于边界、刚好跨过边界的输入。",
                "fix": "为每个边界测试边界值以及相邻的有效值。",
            },
        ],
        "exercises": [
            {
                "id": "branches-ex1",
                "level": "基础",
                "prompt": "输入整数 n，若 n 大于 0 输出 Positive，否则输出 Not positive。",
                "input": "3",
                "output": "Positive",
                "hint": "使用 if...else，条件为 n > 0。",
            },
            {
                "id": "branches-ex2",
                "level": "基础",
                "prompt": "输入整数 score，60 分及以上输出 Pass，否则输出 Fail。",
                "input": "60",
                "output": "Pass",
                "hint": "注意边界 60 应归入 Pass，条件使用 score >= 60。",
            },
            {
                "id": "branches-ex3",
                "level": "提高一点",
                "prompt": "输入整数 month（1 到 12），使用 switch 判断月份：1、2、12 输出 Winter；3 到 5 输出 Spring；其他输入输出 Other。请注意 switch 的固定值匹配方式。",
                "input": "4",
                "output": "Spring",
                "hint": "多个 case 可以共享同一组语句，但每组处理结束后要合理 break。",
            },
        ],
        "summary": [
            "if 根据条件决定是否执行语句块。",
            "if...else 在两个分支中选择一个执行。",
            "else if 可以按顺序处理多种互斥情况。",
            "嵌套 if 可以表达层次判断，但不宜嵌套过深。",
            "switch 适合固定值匹配；case 通常需要 break，default 处理其他值。",
            "分支题必须检查条件覆盖、顺序和边界值。",
        ],
        "mastery_check": [
            "我能写出 if 和 if...else 的基本结构。",
            "我能使用 else if 处理多个互斥区间。",
            "我知道条件检查顺序会影响最终执行的分支。",
            "我能解释 switch 中 case、break 和 default 的作用。",
            "我知道 switch 适合固定值，不适合直接判断数值范围。",
            "我会检查分支是否覆盖所有有效输入。",
            "我会用边界值和相邻值测试分支程序。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课先建立 if/else、else if、嵌套判断和 switch 的语法与控制流概念。洛谷题号待逐题核验后再绑定，避免题目与知识点不匹配。",
    }
]
