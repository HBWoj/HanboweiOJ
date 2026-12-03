"""Reviewed lesson on C++ identifiers, keywords, literals, and expressions."""

IDENTIFIER_LESSONS = [
    {
        "id": "beginner.cpp.identifiers.lesson-01",
        "knowledge_point_id": "beginner.cpp.identifiers",
        "title": "标识符、关键字与表达式",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 50,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "C++基础：关键字、标识符、常量、变量、字符串和表达式。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "认识 C++ 程序的基本结构。",
            "知道如何使用 cin 读取数据、cout 输出结果。",
        ],
        "objectives": [
            "理解关键字、标识符和字面量的区别。",
            "掌握标识符的合法命名规则，并能识别非法名称。",
            "理解表达式由数据、变量和运算符组成，表达式可以计算出结果。",
            "能区分字符字面量与字符串字面量。",
            "能根据运算优先级和括号正确分析简单表达式。",
        ],
        "core_idea": "关键字是 C++ 语言保留的特殊单词；标识符是程序员为变量等对象取的名字；表达式则描述如何计算并产生一个值。",
        "classroom_exercises": [
            "判断 int、total、while、_count、2nd 哪些可以作为变量名，并说明理由。",
            "给出 3 个表达式，让学生先估算结果，再用 C++ 程序验证。",
        ],
        "next_lesson": "继续学习常量与变量，理解变量定义、初始化、赋值以及 const 常量。",
        "sections": [
            {
                "heading": "一、关键字：语言已经占用的单词",
                "paragraphs": [
                    "C++ 中有一些单词具有固定的语言含义，例如 int 表示一种整数类型，if 用于条件判断，while 用于循环。这些单词叫作关键字。",
                    "关键字已经被 C++ 语言占用，不能再拿来作为变量名。例如 int if = 3; 是错误的，因为 if 是关键字。",
                    "关键字通常使用小写形式。C++ 区分大小写，因此 int 和 Int 不是同一个拼写；但不要利用大小写差异给代码制造混乱。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int score = 90; // int 是关键字，score 是程序员取的名字\n    std::cout << score << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "二、标识符：给程序中的对象取名字",
                "paragraphs": [
                    "标识符是程序员为变量、函数等对象取的名字。合法标识符通常由英文字母、数字和下划线组成，不能以数字开头，也不能与关键字相同。",
                    "例如 score、total_1、_count 都符合基本命名规则；2score 因为以数字开头而不合法；total-score 含有减号，也不合法。",
                    "C++ 区分大小写，sum、Sum 和 SUM 是不同标识符。建议使用含义清楚的名称，例如 student_count，而不是随意使用难以理解的字母组合。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int student_count = 28; // 字母和下划线组成的合法标识符\n    int group2 = 4;          // 数字可以出现在名称中间或末尾\n    std::cout << student_count + group2 << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "三、字面量：直接写在代码里的数据",
                "paragraphs": [
                    "字面量是直接写在程序代码中的固定数据。例如 25 是整数字面量，3.14 是浮点数字面量，'A' 是字符字面量，\"Hello\" 是字符串字面量。",
                    "字符字面量使用单引号，通常表示一个字符；字符串字面量使用双引号，可以表示一段文字。'A' 和 \"A\" 看起来相似，但类型和用途不同。",
                    "true 和 false 是布尔字面量，分别表示逻辑真和逻辑假。字面量不是变量名，不需要先定义就可以直接出现在表达式中。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int age = 12;             // 12 是整数字面量\n    char grade = 'A';         // 'A' 是字符字面量\n    const char* greeting = \"Hi\"; // \"Hi\" 是字符串字面量\n    bool passed = true;       // true 是布尔字面量\n    std::cout << age << ' ' << grade << ' ' << greeting << ' ' << passed << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "四、表达式：描述一次计算",
                "paragraphs": [
                    "表达式由字面量、运算符以及括号等组成，计算后会得到一个结果。例如 2 + 3、7 * (4 + 1) 都是表达式。后续学习变量后，还会把变量放进表达式中。",
                    "表达式可以出现在赋值语句右边、输出语句中，也可以作为条件判断。例如 int total = price * count; 中的 price * count 就是一个表达式。",
                    "表达式的结果类型与参与运算的数据类型有关。两个整数相除通常得到整数结果；如果需要小数，应让至少一个操作数是浮点数，例如 5.0 / 2。",
                ],
                "input": "7 2",
                "output": "9\n3\n3.5",
                "code": "#include <iostream>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << a + b << '\\n';       // 加法表达式\n    std::cout << a / b << '\\n';       // 整数除法，结果为 3\n    std::cout << static_cast<double>(a) / b << '\\n'; // 浮点除法，结果为 3.5\n    return 0;\n}",
            },
            {
                "heading": "五、括号与运算顺序",
                "paragraphs": [
                    "表达式中有多个运算符时，C++ 会按照运算符优先级和结合性确定计算顺序。初学阶段不要靠猜测，遇到不确定的复杂表达式，主动添加括号。",
                    "例如 2 + 3 * 4 先计算乘法，结果是 14；(2 + 3) * 4 先计算括号里的加法，结果是 20。",
                    "括号不仅能改变计算顺序，还能让代码更容易阅读。写程序时应优先保证含义清楚，而不是刻意写成最短的表达式。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int first = 2 + 3 * 4;       // 先乘后加，结果为 14\n    int second = (2 + 3) * 4;    // 先算括号，结果为 20\n    std::cout << first << '\\n';\n    std::cout << second << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "六、完整例题：计算购物总价",
                "paragraphs": [
                    "题目：输入商品单价 price 和购买数量 quantity，输出总价。假设单价可以有小数，数量是非负整数。",
                    "分析：price 使用 double，quantity 使用 int；total = price * quantity 是一个乘法表达式。变量名要能体现数据含义。",
                    "本例使用固定两位小数输出。真实题目若规定其他格式，应以题目要求为准。",
                ],
                "input": "12.5 3",
                "output": "37.50",
                "code": "#include <iomanip>\n#include <iostream>\n\nint main() {\n    double price;\n    int quantity;\n    std::cin >> price >> quantity;\n\n    double total = price * quantity; // 表达式计算商品总价\n    std::cout << std::fixed << std::setprecision(2);\n    std::cout << total << '\\n';\n    return 0;\n}",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把 if、int、while 等关键字用作变量名。",
                "why": "关键字已经有固定语言含义，不能被重新定义为普通标识符。",
                "fix": "换成有意义且不与关键字冲突的名称，例如 score、count。",
            },
            {
                "mistake": "变量名以数字开头，或包含减号等符号。",
                "why": "标识符有明确的组成规则，减号会被识别为运算符。",
                "fix": "以字母或下划线开头，只使用字母、数字和下划线。",
            },
            {
                "mistake": "把 'A' 和 \"A\" 当作完全相同的数据。",
                "why": "单引号表示字符字面量，双引号表示字符串字面量。",
                "fix": "单个字符使用单引号，文本使用双引号。",
            },
            {
                "mistake": "认为表达式中的运算一定从左到右执行。",
                "why": "运算符有优先级和结合性，乘除通常先于加减。",
                "fix": "不确定时加括号，并用小程序验证自己的理解。",
            },
            {
                "mistake": "用整数相除，却期待得到小数。",
                "why": "两个整数进行除法时会执行整数除法。",
                "fix": "需要小数结果时，先将一个操作数转换为浮点类型。",
            },
        ],
        "exercises": [
            {
                "id": "lesson06-ex1",
                "level": "基础",
                "prompt": "判断 total、3rd、while、student_2、my-score 哪些是合法标识符。",
                "input": "",
                "output": "合法：total、student_2；不合法：3rd（数字开头）、while（关键字）、my-score（含减号）。",
                "hint": "检查开头字符、组成字符以及是否为关键字。",
            },
            {
                "id": "lesson06-ex2",
                "level": "基础",
                "prompt": "分别写出字符 A 和字符串 ABC 的字面量形式。",
                "input": "",
                "output": "'A' 和 \"ABC\"。",
                "hint": "字符使用单引号，字符串使用双引号。",
            },
            {
                "id": "lesson06-ex3",
                "level": "提高一点",
                "prompt": "输入两个整数 a、b，输出 a+b、a*b 和浮点除法 a/b。假设 b 不为 0。",
                "input": "9 2",
                "output": "11\n18\n4.5",
                "hint": "浮点除法可以使用 static_cast<double>(a) / b。",
            },
        ],
        "summary": [
            "关键字是 C++ 语言保留的单词，不能作为普通标识符。",
            "标识符由字母、数字和下划线组成，不能以数字开头，也不能是关键字。",
            "字面量是直接写在代码中的数据；字符使用单引号，字符串使用双引号。",
            "表达式由数据和运算符等组成，计算后会产生结果。",
            "理解运算优先级；复杂表达式主动使用括号提高可读性。",
            "整数除法会丢弃小数部分，需要小数结果时应使用浮点运算。",
        ],
        "mastery_check": [
            "我能区分关键字和标识符。",
            "我能判断一个名称是否符合标识符规则。",
            "我能区分字符字面量和字符串字面量。",
            "我能识别简单的算术表达式和关系表达式。",
            "我能解释 2 + 3 * 4 与 (2 + 3) * 4 的结果不同。",
            "我能区分整数除法和浮点除法。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课不绑定未经核验的洛谷题号。重点是语言基础概念与表达式阅读能力；题目映射待逐题核对题意、难度和知识点后再发布。",
    }
]
