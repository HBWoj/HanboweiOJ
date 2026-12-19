"""Reviewed beginner lesson on arithmetic, relational, and logical operators."""

OPERATOR_LESSONS = [
    {
        "id": "beginner.cpp.operators.lesson-01",
        "knowledge_point_id": "beginner.cpp.operators",
        "title": "基本运算符：算术、比较与逻辑",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 50,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "C++基础：掌握算术、关系和逻辑运算。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会定义 int、long long 和 bool 等基本类型变量。",
            "理解赋值语句、表达式以及 cin、cout 的基本用法。",
        ],
        "objectives": [
            "能正确使用加、减、乘、除和取余运算符。",
            "理解整数除法、负数取余和除数不能为零等规则。",
            "能使用关系运算符比较两个值，并理解结果为 bool。",
            "能使用逻辑与、逻辑或、逻辑非组合条件。",
            "能通过括号让复杂表达式的含义清楚、可靠。",
        ],
        "core_idea": "运算符告诉计算机如何处理数据：算术运算得到数值，关系运算得到真假，逻辑运算把真假条件组合起来。",
        "classroom_exercises": [
            "给出 17 和 5，让学生分别计算 +、-、*、/、% 的结果，并解释整数除法。",
            "判断年龄是否在 10 到 15 岁之间，分别用逻辑与和逻辑或写出条件。",
        ],
        "next_lesson": "自增与自减：理解 ++、-- 的前置与后置形式及其表达式结果。",
        "sections": [
            {
                "heading": "一、算术运算符：让数字进行计算",
                "paragraphs": [
                    "常见算术运算符有 +（加）、-（减）、*（乘）、/（除）和 %（取余）。例如 17 + 5 得到 22，17 % 5 得到 2，因为 17 除以 5 的余数是 2。",
                    "当 / 两边都是整数时，执行整数除法，小数部分会被舍去。例如 17 / 5 的结果是 3，而不是 3.4。若需要小数，可以让其中一个操作数先转换为 double。",
                    "% 是整数取余运算符，不能用于浮点数；除数不能为 0。初学时先在除数确定非零后再进行 / 或 % 运算。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int a = 17;\n    int b = 5;\n    std::cout << a + b << '\\n'; // 22\n    std::cout << a - b << '\\n'; // 12\n    std::cout << a * b << '\\n'; // 85\n    std::cout << a / b << '\\n'; // 3，整数除法\n    std::cout << a % b << '\\n'; // 2，余数\n    return 0;\n}",
            },
            {
                "heading": "二、关系运算符：比较大小与是否相等",
                "paragraphs": [
                    "关系运算符用于比较两个值，常见的有 <、>、<=、>=、== 和 !=。它们分别表示小于、大于、小于或等于、大于或等于、等于和不等于。",
                    "关系表达式的结果是 bool 类型，只有 true（真）和 false（假）两种。比如 8 > 5 的结果为 true，8 == 5 的结果为 false。",
                    "特别注意：== 是比较是否相等；= 是赋值。把二者混淆是初学者常见错误。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int score = 86;\n    bool passed = (score >= 60); // 比较结果保存为 bool\n    std::cout << (score == 86) << '\\n'; // 1，表示真\n    std::cout << (score != 60) << '\\n'; // 1，表示真\n    std::cout << passed << '\\n';       // 1，表示真\n    return 0;\n}",
            },
            {
                "heading": "三、逻辑运算符：组合多个条件",
                "paragraphs": [
                    "逻辑与 && 表示两个条件都为真，整体才为真；逻辑或 || 表示至少一个条件为真，整体就为真；逻辑非 ! 会把真假反过来。",
                    "例如年龄 age 在 10 到 15（含边界）之间，可以写 age >= 10 && age <= 15。注意不能写成 10 <= age <= 15，因为 C++ 会把它按两个步骤计算，结果可能与想象不同。",
                    "&& 和 || 具有短路求值特点：左边已经能决定整个结果时，右边可能不会执行。初学阶段不要把会改变变量值的操作藏在逻辑表达式里。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int age;\n    std::cin >> age;\n\n    bool in_range = (age >= 10 && age <= 15); // 两个条件都要成立\n    bool outside = (age < 10 || age > 15);   // 至少一个条件成立\n    std::cout << in_range << '\\n';\n    std::cout << !in_range << '\\n';\n    std::cout << outside << '\\n';\n    return 0;\n}",
                "input": "12",
                "output": "1\n0\n0",
            },
            {
                "heading": "四、综合例题：判断是否符合报名条件",
                "paragraphs": [
                    "题目：输入年龄 age 和积分 score。如果年龄在 10 到 15 岁之间（包含 10 和 15），并且积分不少于 60，输出 1；否则输出 0。",
                    "分析：年龄范围需要两个条件同时成立，所以使用 &&；积分达标使用 >=。最后把两个条件再用 && 连接。",
                    "先把每个小条件分别读懂，再用括号组合。这样比直接写一长串表达式更容易检查。",
                ],
                "input": "12 75",
                "output": "1",
                "code": "#include <iostream>\n\nint main() {\n    int age, score;\n    std::cin >> age >> score;\n\n    bool age_ok = (age >= 10 && age <= 15); // 年龄在规定范围内\n    bool score_ok = (score >= 60);          // 积分达到要求\n    bool eligible = (age_ok && score_ok);   // 两项都满足才符合条件\n\n    std::cout << eligible << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "五、运算顺序与安全习惯",
                "paragraphs": [
                    "一个表达式里可能同时出现算术、比较和逻辑运算。C++ 有明确的优先级规则，但初学时不必靠背诵复杂表格解决所有问题。",
                    "建议把比较条件分别加括号，例如 (age >= 10) && (age <= 15)。括号不会改变原本正确的逻辑，却能减少误读。",
                    "写完表达式后，用边界数据检查：恰好等于最小值、恰好等于最大值、比边界小 1、比边界大 1。还要检查除数是否可能为 0，以及整数计算是否可能超出类型范围。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int x;\n    std::cin >> x;\n\n    bool is_two_digit = (x >= 10) && (x <= 99);\n    bool is_even = (x % 2 == 0); // 偶数除以 2 的余数为 0\n    std::cout << (is_two_digit && is_even) << '\\n';\n    return 0;\n}",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把整数除法 17 / 5 当成 3.4。",
                "why": "两个整数相除执行整数除法，小数部分会被舍去。",
                "fix": "需要小数结果时，先将一个操作数转换为 double。",
            },
            {
                "mistake": "认为 % 可以处理小数，或允许除数为 0。",
                "why": "% 是整数取余运算符，除数为 0 会造成未定义行为。",
                "fix": "只对整数使用 %，并在运算前确保除数不为 0。",
            },
            {
                "mistake": "把比较相等写成 =，或把赋值写成 ==。",
                "why": "= 用于赋值，== 用于比较是否相等。",
                "fix": "读一遍语句：如果是在提问是否相等，应使用 ==。",
            },
            {
                "mistake": "把区间判断写成 10 <= age <= 15。",
                "why": "C++ 不支持数学式的连续比较，这个表达式会分步计算。",
                "fix": "写成 (age >= 10) && (age <= 15)。",
            },
            {
                "mistake": "把 && 和 || 的含义弄反。",
                "why": "&& 要求两边都真，|| 只要求至少一边真。",
                "fix": "把条件翻译成中文：都满足用 &&，满足其一用 ||。",
            },
        ],
        "exercises": [
            {
                "id": "operators-ex1",
                "level": "基础",
                "prompt": "输入两个整数 a、b（b 不为 0），输出 a/b 和 a%b。",
                "input": "23 4",
                "output": "5\n3",
                "hint": "两个变量都是 int，因此 / 是整数除法，% 得到余数。",
            },
            {
                "id": "operators-ex2",
                "level": "基础",
                "prompt": "输入一个整数 n，判断它是否为偶数，是则输出 1，否则输出 0。",
                "input": "18",
                "output": "1",
                "hint": "偶数除以 2 的余数为 0，使用 n % 2 == 0。",
            },
            {
                "id": "operators-ex3",
                "level": "提高一点",
                "prompt": "输入整数 x，若 x 是 100 到 999 之间的奇数（包含 100 和 999 的边界判断），输出 1，否则输出 0。",
                "input": "135",
                "output": "1",
                "hint": "范围判断用 &&，奇数判断用 x % 2 != 0。",
            },
        ],
        "summary": [
            "+、-、*、/ 是常见算术运算符，% 用于整数取余。",
            "两个整数相除执行整数除法；除数不能为 0。",
            "<、>、<=、>=、==、!= 用于比较，结果是 bool。",
            "&& 表示并且，|| 表示或者，! 表示取反。",
            "区间判断要拆成两个比较条件，再用 && 连接。",
            "复杂表达式主动加括号，并用边界数据检查。",
        ],
        "mastery_check": [
            "我能说出 / 和 % 的区别。",
            "我知道两个整数相除为什么可能得不到小数。",
            "我能区分 = 和 ==。",
            "我能用关系运算符判断大小和相等。",
            "我能正确使用 &&、|| 和 !。",
            "我能正确写出一个闭区间的判断条件。",
            "我会检查除数为零和边界值问题。",
        ],
        "luogu_problems": [],
        "teacher_note": "P5703「苹果采购」作为基础巩固题，直接练习乘法运算符 * 和按题意组织输入输出。题目给出两个不超过 10^9 的正整数，并保证答案在 int 范围内，因此 int 足够；教学时可借此强调应依据题目范围选择类型，而不是一律使用 long long。",
    }
]
