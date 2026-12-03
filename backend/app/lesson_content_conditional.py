"""Beginner lesson on the conditional (ternary) operator."""

CONDITIONAL_LESSONS = [
    {
        "id": "beginner.cpp.conditional.lesson-01",
        "knowledge_point_id": "beginner.cpp.conditional",
        "title": "条件运算符：用 ? : 做简单选择",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 40,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "使用条件运算符表达简单的二选一结果。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用变量、赋值语句和 cout 输出结果。",
            "理解关系运算符的比较结果为 bool。",
            "能读懂简单的 if...else 分支结构。",
        ],
        "objectives": [
            "认识条件运算符 ?: 的基本结构和含义。",
            "能根据条件在两个表达式中选择一个结果。",
            "理解条件表达式的结果可以赋值给变量或直接输出。",
            "知道复杂判断和多条执行语句更适合使用 if...else。",
            "能使用括号和边界测试检查条件表达式。",
        ],
        "core_idea": "条件运算符把一个简单的二选一写成一个表达式：先判断条件，条件为真就选择问号后面的表达式，否则选择冒号后面的表达式。",
        "classroom_exercises": [
            "输入两个整数，使用条件运算符求出较大的数；两个数相等时输出这个数。",
            "输入一个整数，使用条件运算符判断它是偶数还是奇数。",
        ],
        "next_lesson": "分支结构：使用 if、else if 和 else 处理多种情况及多条执行语句。",
        "sections": [
            {
                "heading": "一、先回忆：程序怎样根据条件作选择",
                "paragraphs": [
                    "生活中常常需要根据条件作选择：如果今天下雨，就带伞；否则，不必带伞。程序也需要这样的判断。",
                    "前面学习的 if...else 可以完成选择。对于只有两个结果、而且每个结果只是一个表达式的简单情况，C++ 还提供了条件运算符 ?:。",
                    "条件运算符不是新的判断规则，它仍然依靠关系运算和逻辑运算得到的真或假来作选择。",
                ],
            },
            {
                "heading": "二、认识 ?: 的结构",
                "paragraphs": [
                    "基本形式是：条件 ? 表达式1 : 表达式2。先计算条件；如果条件为真，整个表达式的结果就是表达式1；如果条件为假，结果就是表达式2。",
                    "注意问号和冒号都不能漏掉。问号后面是真时选择的结果，冒号后面是假时选择的结果。",
                    "例如 int bigger = (a > b) ? a : b; 表示 a 比 b 大时选择 a，否则选择 b。若 a 和 b 相等，选择 b，但数值仍然正确。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int a = 7;\n    int b = 4;\n    int bigger = (a > b) ? a : b; // 条件为真，选择 a\n    std::cout << bigger << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "7",
            },
            {
                "heading": "三、把选择结果保存或直接输出",
                "paragraphs": [
                    "条件运算符是一个表达式，因此可以把它的结果赋给变量，也可以放在 cout 中直接输出。",
                    "例如 int result = (score >= 60) ? 1 : 0; 表示分数达到 60 分时 result 为 1，否则为 0。",
                    "条件两边的表达式应当能形成合适的共同结果类型。初学时尽量让两个分支返回同一种简单类型，例如都返回 int。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int score;\n    std::cin >> score;\n    int passed = (score >= 60) ? 1 : 0; // 达标选 1，否则选 0\n    std::cout << passed << '\\n';\n    return 0;\n}",
                "input": "75",
                "output": "1",
            },
            {
                "heading": "四、综合例题：判断奇偶",
                "paragraphs": [
                    "题目：输入一个整数 n，如果 n 除以 2 的余数是 0，输出 Even；否则输出 Odd。",
                    "分析：n % 2 == 0 是判断偶数的条件。条件为真时选择字符串 Even，否则选择字符串 Odd。",
                    "这里两个分支都是字符串字面量，类型相容，可以作为条件运算符的两个结果。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    std::cout << ((n % 2 == 0) ? \"Even\" : \"Odd\") << '\\n';\n    return 0;\n}",
                "input": "13",
                "output": "Odd",
            },
            {
                "heading": "五、什么时候用条件运算符，什么时候用 if...else",
                "paragraphs": [
                    "条件运算符适合简单的二选一表达式，例如选择较大值、给变量赋 1 或 0、选择一段简短文本。",
                    "如果每种情况需要执行多条语句、需要继续判断多个条件，或者表达式变得很长，就使用 if...else。清楚易读比代码短更重要。",
                    "不要连续嵌套很多个 ?: 来代替多层分支。写完条件后，测试条件刚好成立、刚好不成立以及边界值。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int temperature;\n    std::cin >> temperature;\n    const char* advice = (temperature < 10) ? \"Wear a coat\" : \"Light clothes\";\n    std::cout << advice << '\\n';\n    return 0;\n}",
                "input": "8",
                "output": "Wear a coat",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "漏写 ? 或 :，或者把它们的顺序写反。",
                "why": "条件运算符必须按 条件 ? 真时结果 : 假时结果 的结构书写。",
                "fix": "先写出完整骨架，再填入条件和两个结果。",
            },
            {
                "mistake": "把条件为真和条件为假时的结果放反。",
                "why": "问号后面对应真，冒号后面对应假。",
                "fix": "先用中文读一遍：如果条件成立选哪个，否则选哪个。",
            },
            {
                "mistake": "把 ?: 当成可以执行多条语句的完整分支结构。",
                "why": "条件运算符产生一个表达式结果，不是语句块。",
                "fix": "每个分支需要多条操作时改用 if...else。",
            },
            {
                "mistake": "条件表达式过长，嵌套很多层 ?:。",
                "why": "复杂嵌套很难阅读，也容易把分支对应关系看错。",
                "fix": "复杂情况使用 if...else if...else，并适当换行。",
            },
            {
                "mistake": "没有检查条件边界。",
                "why": "例如判断是否及格时，恰好 60 分是重要边界。",
                "fix": "至少测试边界值、边界前一个值和边界后一个值。",
            },
        ],
        "exercises": [
            {
                "id": "conditional-ex1",
                "level": "基础",
                "prompt": "输入整数 x，使用条件运算符输出 x 是否为正数：正数输出 1，否则输出 0。",
                "input": "6",
                "output": "1",
                "hint": "条件写 x > 0，两个结果分别写 1 和 0。",
            },
            {
                "id": "conditional-ex2",
                "level": "基础",
                "prompt": "输入两个整数 a、b，使用条件运算符输出较小值。",
                "input": "9 4",
                "output": "4",
                "hint": "如果 a < b，选择 a，否则选择 b。",
            },
            {
                "id": "conditional-ex3",
                "level": "提高一点",
                "prompt": "输入一个整数 score，达到 60 分输出 Pass，否则输出 Try again。",
                "input": "60",
                "output": "Pass",
                "hint": "注意 60 分本身也应当达到要求，条件使用 >=。",
            },
        ],
        "summary": [
            "条件运算符的结构是 条件 ? 真时表达式 : 假时表达式。",
            "条件为真时选择问号后面的表达式，条件为假时选择冒号后面的表达式。",
            "条件运算符是表达式，可以赋值给变量或用于输出。",
            "简单二选一可以使用 ?:；多条语句或复杂判断应使用 if...else。",
            "用括号和边界数据检查表达式，让程序清楚可靠。",
        ],
        "mastery_check": [
            "我能正确写出 ?: 的基本结构。",
            "我知道问号后面对应条件为真时的结果。",
            "我知道冒号后面对应条件为假时的结果。",
            "我能用条件运算符求两个数中的较大值或较小值。",
            "我能判断什么时候应该改用 if...else。",
            "我会测试条件边界，特别是等于边界的情况。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课使用短小的二选一示例建立表达式概念。暂不绑定未经逐题核验的洛谷题号；多分支和多语句控制流程留到 if...else 专题系统讲解。",
    }
]
