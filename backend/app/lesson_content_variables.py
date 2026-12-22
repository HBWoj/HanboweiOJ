"""Second foundational lesson: constants and variables."""

VARIABLE_LESSONS = [
    {
        "id": "beginner.cpp.constants_variables.lesson-01",
        "knowledge_point_id": "beginner.cpp.constants_variables",
        "title": "认识常量与变量",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 50,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "认识关键字、标识符、常量和变量；掌握变量与常量的基本定义和使用。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "知道 C++ 程序通过 main 函数开始执行。",
            "会使用 cin 读取数据、cout 输出结果。",
        ],
        "objectives": [
            "理解变量是有名字、能保存数据的存储位置。",
            "能区分变量定义、赋值和初始化。",
            "掌握 int、long long、double、char、bool 的基本用途。",
            "理解 const 定义的常量不能在定义后重新赋值。",
            "能根据题意选择合适的数据类型和变量名。",
        ],
        "core_idea": "变量保存会变化的数据，常量保存不应改变的数据；类型决定数据的表示范围和可进行的运算。",
        "classroom_exercises": [
            "判断保存学生人数、圆面积、一个字母分别适合使用哪种基本类型，并说明理由。",
            "解释 int x = 7;、x = 9;、const int LIMIT = 100; 三行代码分别做了什么。",
        ],
        "next_lesson": "基本数据类型与类型转换：深入理解整数、浮点数、字符和类型转换规则。",
        "sections": [
            {
                "heading": "一、变量：给数据一个名字",
                "paragraphs": [
                    "程序经常需要暂时保存数据。例如，计算两个数的和时，需要先记住输入的两个数。变量就像一个贴有标签的小盒子：盒子有名字，里面保存一个值。",
                    "变量由数据类型和变量名组成。数据类型告诉编译器这个盒子准备保存哪一类数据；变量名帮助我们在程序中找到它。",
                    "定义变量的基本形式是：数据类型 变量名;。例如 int score; 表示定义一个名为 score、用于保存整数的变量。",
                    "变量名应当表达用途。score、age、total 比 a、b、c 更容易读懂；但在短小的数学表达式中，a、b、n 也很常见。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int score;          // 定义一个整数变量，名字是 score\n    score = 95;         // 把 95 保存到 score 中\n    cout << score << '\\n';  // 输出变量当前保存的值\n    return 0;\n}",
            },
            {
                "heading": "二、初始化、赋值和重新赋值",
                "paragraphs": [
                    "初始化是在定义变量时就给它一个初始值，例如 int age = 12;。这样变量一创建就有明确的值。",
                    "赋值是把一个值保存到已经定义的变量中，例如 age = 13;。等号左边是接收新值的变量，右边是要计算或保存的表达式。",
                    "变量的值可以改变。执行 age = age + 1; 时，程序先计算右边原来的 age 加 1，再把结果保存回 age。",
                    "不要把数学中的等式和程序中的赋值混为一谈。程序语句 age = age + 1; 是一次更新操作，不是在判断等式是否成立。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int age = 12;          // 定义时初始化为 12\n    age = age + 1;         // 取出原值，加 1，再存回变量\n    cout << age << '\\n';  // 输出 13\n    return 0;\n}",
            },
            {
                "heading": "三、常见基本数据类型",
                "paragraphs": [
                    "int 通常用于保存普通范围内的整数；long long 用于可能超过 int 范围的整数，例如较大的计数或乘积。",
                    "double 用于保存带小数部分的数，例如平均值和长度测量结果。计算结果可能存在浮点精度误差，不能总是假设小数能被精确保存。",
                    "char 用于保存一个字符，例如 'A' 或 '7'。字符要使用单引号；字符串通常使用双引号。",
                    "bool 只有 true 和 false 两种逻辑值，常用于保存条件判断结果。",
                    "选择类型时要看题目给出的数据范围和运算过程。两个 int 相乘也可能超出 int 的范围；需要时应提前使用 long long 保存并参与计算。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int count = 20;          // 普通整数\n    long long total = 3000000000LL; // 较大的整数\n    double average = 87.5;   // 带小数的数\n    char grade = 'A';        // 单个字符，使用单引号\n    bool passed = true;      // 逻辑值：真或假\n\n    cout << count << '\\n';\n    cout << total << '\\n';\n    cout << average << '\\n';\n    cout << grade << '\\n';\n    cout << passed << '\\n'; // 默认输出 1，false 默认输出 0\n    return 0;\n}",
            },
            {
                "heading": "四、常量：定义后不再改变",
                "paragraphs": [
                    "有些数据在程序运行过程中不应该改变，例如圆周率近似值、固定的换算系数。可以使用 const 定义常量。",
                    "常见写法是 const 数据类型 名字 = 初始值;。例如 const double PI = 3.141592653589793;。",
                    "常量必须在定义时初始化，之后不能再次赋值。把不应改变的值定义为常量，可以减少误修改，也能让代码意图更清楚。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    const double PI = 3.141592653589793; // 定义圆周率常量\n    double radius;\n    cin >> radius;\n    double area = PI * radius * radius;  // 使用常量计算圆面积\n    cout << area << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "五、完整例题：计算总价和平均数",
                "paragraphs": [
                    "题目：输入三件物品的整数价格，输出总价和平均价格。假设每件价格都在 0 到 1000000000 之间。",
                    "分析：三个价格相加可能超过 int 的常见范围，因此使用 long long 保存总价。平均价格可能带小数，因此使用 double 保存平均值。",
                    "先读入三个整数，再计算总价。计算平均数时，使用 3.0 参与除法，确保得到浮点结果，而不是整数除法。",
                ],
                "input": "1000000000 1000000000 500000000",
                "output": "2500000000\n833333333.33",
                "code": "#include <iomanip>\n#include <iostream>\nusing namespace std;\n\nint main() {\n    long long a, b, c;              // 保存三个整数价格\n    cin >> a >> b >> c;             // 依次读入三个价格\n\n    long long total = a + b + c;    // 计算总价，使用 long long\n    double average = total / 3.0;    // 使用 3.0 进行浮点除法\n\n    cout << total << '\\n';\n    cout << fixed << setprecision(2) << average << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "六、变量命名与书写规范",
                "paragraphs": [
                    "变量名可以由英文字母、数字和下划线组成，但不能以数字开头，也不能使用 C++ 关键字作为变量名。",
                    "C++ 区分大小写，score、Score 和 SCORE 是三个不同的名字。",
                    "建议使用能表达含义的英文单词或组合，例如 student_count、total_score。不要把一个变量在不同地方随意改作不同用途。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "定义变量后没有赋值就直接使用。",
                "why": "局部变量不会自动获得我们想要的初始值，读取未初始化变量会导致不确定结果。",
                "fix": "定义时初始化，或在使用前通过输入或赋值语句明确设置值。",
            },
            {
                "mistake": "把字符写成双引号，或把字符串写成单引号。",
                "why": "单引号用于字符字面量，双引号用于字符串字面量。",
                "fix": "单个字符写成 'A'，一段文字写成 \"ABC\"。",
            },
            {
                "mistake": "把 int 当作可以保存任意大的整数。",
                "why": "每种整数类型都有表示范围，超出范围会产生错误结果。",
                "fix": "认真查看题目数据范围，较大的整数及其乘积考虑使用 long long。",
            },
            {
                "mistake": "认为 const 变量可以在后面继续赋值。",
                "why": "const 表示该对象不能通过普通赋值修改。",
                "fix": "在定义常量时确定初始值，后续只读取和使用它。",
            },
            {
                "mistake": "用 total / 3 计算平均数，却希望得到小数。",
                "why": "当两个操作数都是整数时，整数除法会丢弃小数部分。",
                "fix": "需要浮点结果时，让至少一个操作数是浮点数，例如 total / 3.0。",
            },
        ],
        "exercises": [
            {
                "id": "lesson02-ex1",
                "level": "基础",
                "prompt": "定义一个整数变量 n，读入一个整数并输出它的两倍。",
                "input": "18",
                "output": "36",
                "hint": "先定义 int n，再读取 n，输出 n * 2。",
            },
            {
                "id": "lesson02-ex2",
                "level": "基础",
                "prompt": "输入一个圆的半径，使用 const 定义圆周率，输出圆的面积。",
                "input": "2",
                "output": "12.5664",
                "hint": "面积公式为 PI * r * r；使用 double 保存半径和面积。",
            },
            {
                "id": "lesson02-ex3",
                "level": "提高一点",
                "prompt": "输入两个不超过 2000000000 的非负整数，输出它们的乘积。",
                "input": "2000000000 2",
                "output": "4000000000",
                "hint": "乘积可能超出 int 的范围；使用 long long 保存输入值和乘积。",
            },
        ],
        "summary": [
            "变量是有名字、能保存数据的存储位置。",
            "初始化发生在定义时；赋值可以在定义后更新变量的值。",
            "int、long long、double、char、bool 分别用于不同类型的数据。",
            "const 用于定义不应被重新赋值的常量。",
            "选择数据类型必须检查数据范围和运算过程，不能只看单个输入值。",
        ],
        "mastery_check": [
            "我能区分变量定义、初始化和赋值。",
            "我能说出 int、long long、double、char、bool 的基本用途。",
            "我能正确区分字符单引号和字符串双引号。",
            "我能使用 const 定义常量。",
            "我能根据题目范围判断何时需要 long long。",
            "我能解释为什么 total / 3 与 total / 3.0 的结果可能不同。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课未绑定未经核验的洛谷题号。题目范围、样例和类型选择已按示例条件设计；教师审核后再添加平台题目映射。",
    }
]
