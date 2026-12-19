"""Third foundational lesson: C++ basic types and safe conversions."""

BASIC_TYPE_LESSONS = [
    {
        "id": "beginner.cpp.basic_types.lesson-01",
        "knowledge_point_id": "beginner.cpp.basic_types",
        "title": "基本数据类型与类型转换",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 60,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "C++基本数据类型：整数、实数、字符和布尔类型；理解基本类型的使用。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会定义和使用变量。",
            "知道 int、long long、double、char、bool 的基本含义。",
            "会使用 cin 和 cout。",
        ],
        "objectives": [
            "理解整数类型与浮点类型在表示数据方面的区别。",
            "能根据数据范围选择 int 或 long long。",
            "理解 double 的近似表示特点，避免用浮点数直接判断精确相等。",
            "理解字符、字符串和布尔值的基本区别。",
            "能识别整数除法与浮点除法，并进行必要的类型转换。",
            "能根据题目要求使用 fixed 和 setprecision 输出指定的小数位数，并理解 fixed 对整数输出没有影响。",
            "能区分字符与字符编码，并使用标准字符函数完成英文大小写转换。",
        ],
        "core_idea": "数据类型不仅决定变量能保存什么，还影响数值范围、运算规则和结果；写程序前要同时检查输入范围与中间计算范围。",
        "classroom_exercises": [
            "为学生人数、城市人口、圆的半径、是否通过考试、单个字母分别选择合适的数据类型，并说明理由。",
            "判断 7 / 2、7 / 2.0、static_cast<double>(7) / 2 的结果类型和数值。",
            "输入一个小写英文字母，使用 std::toupper 转换为大写，并说明为什么输出前要转回 char。",
            "输入总量和人数，计算人均分配量并固定输出三位小数，同时计算整数数量。",
        ],
        "next_lesson": "头文件与命名空间：理解 #include、标准库和 using namespace std 的作用。",
        "sections": [
            {
                "heading": "一、整数类型：先看数据范围",
                "paragraphs": [
                    "整数没有小数部分。C++ 常见的整数类型有 int 和 long long。它们都能保存整数，但能表示的范围不同。",
                    "在常见的竞赛环境中，int 通常是 32 位有符号整数，范围约为 -21 亿到 21 亿；long long 通常是 64 位有符号整数，范围远大于 int。具体范围以目标编译环境为准。",
                    "不能只看输入的单个数，还要看计算过程。例如两个约 20 亿的数相乘，结果可能远远超过 int 的范围。应当在计算前就使用 long long 保存操作数和结果。",
                    "给 long long 类型的较大整数常量添加 LL 后缀，例如 3000000000LL，可以明确告诉编译器这是 long long 整数常量。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int students = 45;                 // 人数通常可以用 int\n    long long population = 3000000000LL; // 较大的整数使用 long long\n    cout << students << '\\n';\n    cout << population << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "二、浮点类型：可以保存小数，但不一定精确",
                "paragraphs": [
                    "float 和 double 都可以保存带小数部分的数。double 通常比 float 提供更高的精度，竞赛中需要一般实数计算时常优先使用 double。",
                    "计算机用有限的二进制位表示实数，有些十进制小数不能被有限位数精确表示。因此，浮点运算结果可能出现非常微小的误差。",
                    "如果题目要求判断两个实数是否足够接近，通常根据题目精度要求设置误差范围，而不是直接使用 a == b。误差范围要结合题目数据和精度要求确定。",
                    "输出小数位数可以使用 iomanip 中的 fixed 和 setprecision。例如 fixed << setprecision(2) 表示固定输出两位小数。",
                ],
                "code": "#include <iomanip>\n#include <iostream>\nusing namespace std;\n\nint main() {\n    double length = 3.5;\n    double width = 2.0;\n    double area = length * width;\n    cout << fixed << setprecision(2) << area << '\\n'; // 输出 7.00\n    return 0;\n}",
            },
            {
                "heading": "三、字符与字符串：单引号和双引号",
                "paragraphs": [
                    "char 用来保存一个字符，例如英文字母 'A'、数字字符 '7'。字符字面量使用单引号。",
                    '字符串表示一段文本，例如 "Hello"，使用双引号。初学阶段可以先用 string 保存字符串，需要包含头文件 <string>。',
                    "字符 '7' 和整数 7 不相同：前者是字符，后者是数值。把字符当作整数参与计算时，程序会按照字符编码等规则处理，不能把它们混为一谈。",
                ],
                "code": "#include <iostream>\n#include <string>\nusing namespace std;\n\nint main() {\n    char grade = 'A';          // 一个字符，使用单引号\n    string name = \"Lin\";     // 一段文字，使用双引号\n    int number = 7;             // 整数 7\n    char digit = '7';           // 字符 7\n    cout << grade << '\\n';\n    cout << name << '\\n';\n    cout << number << '\\n';\n    cout << digit << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "四、布尔类型：只有 true 和 false",
                "paragraphs": [
                    "bool 用来表示逻辑真假，只有 true 和 false 两种值。它常用于保存条件判断的结果。",
                    "默认情况下，cout 输出 bool 值时，true 显示为 1，false 显示为 0。如果希望显示单词，可以使用 boolalpha；恢复数字形式可以使用 noboolalpha。",
                ],
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int score = 90;\n    bool passed = (score >= 60); // 条件成立，passed 为 true\n    cout << passed << '\\n';    // 默认输出 1\n    cout << boolalpha << passed << '\\n'; // 输出 true\n    return 0;\n}",
            },
            {
                "heading": "五、类型转换：运算前先想清楚结果",
                "paragraphs": [
                    "当不同类型的数据一起运算时，C++ 会按照规则进行类型转换。有些转换由编译器自动完成，有些需要程序员明确写出。",
                    "两个整数相除，结果仍是整数，小数部分会被舍去。例如 7 / 2 的结果是 3；如果写成 7 / 2.0，结果是 3.5。",
                    "static_cast<double>(a) 可以把 a 转换为 double。它能让转换意图更清楚，也有助于避免整数除法造成的错误。",
                    "把较大范围的数转换成较小范围的类型，可能丢失信息或产生超出范围的问题。不要为了消除编译提示而随意强制转换。",
                ],
                "input": "7 2",
                "output": "3\n3.5",
                "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int a, b;\n    cin >> a >> b;\n\n    int integer_result = a / b; // 整数除法，小数部分被舍去\n    double real_result = static_cast<double>(a) / b; // 先转为 double\n\n    cout << integer_result << '\\n';\n    cout << real_result << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "六、完整例题：计算平均分",
                "paragraphs": [
                    "题目：输入三名同学的整数成绩，输出平均分，保留两位小数。",
                    "分析：成绩本身是整数，可以用 int 保存；总分使用 int 足够（每人成绩在 0 到 100 之间）；平均分可能有小数，因此使用 double。",
                    "计算平均分时使用 total / 3.0，避免整数除法。输出格式使用 fixed 和 setprecision(2)。",
                ],
                "input": "90 85 88",
                "output": "87.67",
                "code": "#include <iomanip>\n#include <iostream>\nusing namespace std;\n\nint main() {\n    int a, b, c;\n    cin >> a >> b >> c;\n\n    int total = a + b + c;\n    double average = total / 3.0; // 3.0 让计算使用浮点除法\n\n    cout << fixed << setprecision(2) << average << '\\n';\n    return 0;\n}",
            },
            {
                "heading": "七、字符转换：把小写英文字母变成大写",
                "paragraphs": [
                    "题目可能要求把输入的小写英文字母转换成对应的大写字母。这里处理的是一个 char 字符，不是整段 string 字符串。",
                    "C++ 的 <cctype> 头文件提供 std::toupper。它接收字符编码值并返回 int；如果把这个 int 当作普通整数输出，屏幕上可能显示编码数字，而不是字母，因此应明确转换回 char。",
                    "为了安全地调用字符转换函数，应先把 char 转成 unsigned char，再传给 std::toupper。这样可以避免某些平台上 signed char 为负值时产生未定义行为。",
                    "对于只包含英文字母的基础题，使用 std::toupper 比直接写 ch - 32 更清楚，也不依赖手动假设字符编码差值。",
                ],
                "input": "q",
                "output": "Q",
                "code": "#include <cctype>\n#include <iostream>\n\nint main() {\n    char ch;\n    std::cin >> ch;\n\n    char upper = static_cast<char>(\n        std::toupper(static_cast<unsigned char>(ch))\n    );\n    std::cout << upper << '\\n';\n    return 0;\n}",
            {
                "heading": "八、综合例题：浮点除法与固定三位小数",
                "paragraphs": [
                    "题目要求输入一个实数总量 t 和一个正整数 n，输出 t / n 的结果，并且必须固定保留三位小数；第二行输出 2 * n 的整数结果。",
                    "总量可能包含小数，因此使用 double 保存 t；人数 n 是正整数，使用 int 保存。计算 t / n 时，右侧 n 会按浮点运算规则转换，结果是浮点数，不会发生两个 int 相除时的小数部分被舍去的问题。",
                    "输出前包含 <iomanip>，使用 std::fixed 和 std::setprecision(3)。fixed 表示按固定小数位格式输出，setprecision(3) 在 fixed 模式下表示小数点后恰好三位，不足补 0。",
                    "fixed 与 setprecision 会影响后续浮点数输出格式，但整数仍按整数格式输出。因此第二行的 2 * n 不会被补成带小数的形式。",
                    "不要把“保留三位小数”理解成只在末尾随意补三个字符；必须让输出格式由标准库控制。也不要把显示精度误认为 double 内部存储变得绝对精确。"
                ],
                "input": "500.0 3",
                "output": "166.667\n6",
                "code": "#include <iomanip>\n#include <iostream>\n\nint main() {\n    double total;\n    int students;\n    std::cin >> total >> students;\n\n    double each = total / students;\n    int cups = 2 * students;\n\n    std::cout << std::fixed << std::setprecision(3) << each << '\\\n';\n    std::cout << cups << '\\\n';\n    return 0;\n}",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "认为 int 可以保存任意大的整数。",
                "why": "每种整数类型都有范围限制，超出范围会导致错误结果。",
                "fix": "查看数据范围和中间计算结果，可能超出 int 时使用 long long。",
            },
            {
                "mistake": "认为 double 能精确保存所有十进制小数。",
                "why": "浮点数采用有限位二进制表示，部分十进制小数只能近似保存。",
                "fix": "根据题目要求处理精度；需要比较实数时通常设计合适的误差范围。",
            },
            {
                "mistake": "把 std::toupper 的返回值直接当作 char 输出，或把它误认为已经是 char。",
                "why": "std::toupper 返回 int；按整数输出时显示的是数值，不是对应字母。",
                "fix": "将结果用 static_cast<char> 明确转换为字符后输出。",
            },
            {
                "mistake": "直接把小写字符减去 32，认为所有 C++ 环境都必须使用同一编码差值。",
                "why": "这种写法依赖 ASCII 等编码假设，不如标准字符转换函数可移植。",
                "fix": "处理英文大小写时优先使用 <cctype> 中的 std::toupper，并按 unsigned char 安全传参。",
            },
            {
                "mistake": "把 '8' 和 8 当成相同的数据。",
                "why": "'8' 是字符，8 是整数，它们的类型和用途不同。",
                "fix": "看清单引号与数据类型；字符参与计算前要明确转换规则。",
            },
            {
                "mistake": "用两个整数相除来计算小数平均值。",
                "why": "整数除法会舍去小数部分。",
                "fix": "使用 3.0 或 static_cast<double>(total) 等方式进行浮点除法。",
            },
            {
                "mistake": "只使用 setprecision(3)，却忘记 fixed，误以为一定会输出三位小数。",
                "why": "没有 fixed 时，setprecision 控制的是有效数字位数，而不是固定的小数位数。",
                "fix": "题目要求固定小数位时，使用 std::fixed << std::setprecision(3)，并通过 0.5、整数结果等输入检查输出形式。",
            },
            {
                "mistake": "认为 fixed 和 setprecision 会把整数也格式化成带小数的形式。",
                "why": "这些格式标志主要控制浮点数输出；整数仍按整数格式输出。",
                "fix": "分别检查浮点输出和整数输出，理解同一条输出流中的类型差异。",
            },
            {
                "mistake": "随意把 long long 转成 int。",
                "why": "目标类型范围较小时，转换可能无法保留原值。",
                "fix": "优先让变量类型从输入到计算结果都足够容纳数据，不做没有必要的窄化转换。",
            },
        ],
        "exercises": [
            {
                "id": "lesson03-ex1",
                "level": "基础",
                "prompt": "输入两个整数，输出它们的整数商。",
                "input": "17 5",
                "output": "3",
                "hint": "两个操作数都是 int 时，/ 执行整数除法。",
            },
            {
                "id": "lesson03-ex2",
                "level": "基础",
                "prompt": "输入两个整数，输出它们相除得到的实数结果。",
                "input": "17 5",
                "output": "3.4",
                "hint": "先把其中一个操作数转换为 double，再进行除法。",
            },
            {
                "id": "lesson03-ex3",
                "level": "提高一点",
                "prompt": "输入一个圆的半径 r，输出圆的面积，结果保留三位小数。半径为正数且不超过 10000。",
                "input": "1",
                "output": "3.142",
                "hint": "使用 double 和 const double PI，并使用 fixed 与 setprecision(3) 控制输出。",
            },
            {
                "id": "lesson03-ex4",
                "level": "基础巩固",
                "prompt": "输入实数总量 t 和正整数 n，输出每人分到的数量（固定三位小数），再输出每人需要 2 个时的杯子总数。",
                "input": "0 1",
                "output": "0.000\\n2",
                "hint": "使用 double 保存总量，使用 std::fixed 与 std::setprecision(3) 控制浮点输出；人数和杯子总数仍是整数。",
            },
        ],
        "summary": [
            "int 和 long long 都保存整数，但表示范围不同。",
            "float 和 double 保存近似实数，double 通常精度更高。",
            "char 保存单个字符，string 保存文本，bool 保存逻辑真假。",
            "整数除法会舍去小数部分；需要小数结果时要进行浮点运算。",
            "类型选择要考虑输入范围、中间结果和最终结果。",
            "固定小数位输出使用 fixed 与 setprecision；fixed 模式下 setprecision(3) 表示小数点后恰好三位。",
        ],
        "mastery_check": [
            "我能说明 int 和 long long 的主要区别。",
            "我知道浮点数可能存在精度误差。",
            "我能区分字符 '7'、整数 7 和字符串 \"7\"。",
            "我能说出 bool 的两种取值。",
            "我能解释 7 / 2 与 7 / 2.0 的不同。",
            "我能使用 static_cast<double> 进行明确的类型转换。",
            "我能使用 fixed 和 setprecision 控制小数输出位数。",
            "我能解释 fixed << setprecision(3) 的含义，并正确处理同一程序中的浮点数与整数输出。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课以类型选择和类型转换为重点。P5704「字母转换」作为字符类型的基础应用：通过 <cctype> 的 std::toupper 完成英文小写转大写，并解释其返回 int、输出时需转回 char；安全传参时先转为 unsigned char。P5706「再分肥宅水」作为浮点除法与格式化输出的综合巩固，重点检查 double、fixed、setprecision(3) 及整数输出不受浮点格式影响。题目只涉及单个英文字符，不应把字符转换方法误推广为 Unicode 中文文本处理。",
    }
]
