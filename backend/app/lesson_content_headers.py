"""Fourth foundational lesson: headers and namespaces."""

HEADER_NAMESPACE_LESSONS = [
    {
        "id": "beginner.cpp.headers_namespaces.lesson-01",
        "knowledge_point_id": "beginner.cpp.headers_namespaces",
        "title": "头文件与命名空间",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 50,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [10],
            "knowledge": "理解 C++ 程序中头文件、标准库和命名空间的基本作用。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "能够编写包含 main 函数的简单 C++ 程序。",
            "会使用 cin、cout 和 string。",
            "知道程序需要包含相应功能的标准库头文件。",
        ],
        "objectives": [
            "理解 #include 的作用，知道头文件提供库功能的声明。",
            "知道 iostream 和 string 头文件的常见用途。",
            "理解 std 是 C++ 标准库使用的命名空间。",
            "能正确使用 std::cout、std::cin、std::string。",
            "理解 using namespace std; 的作用，并能识别名称冲突风险。",
        ],
        "core_idea": "头文件让程序能够使用相应库提供的功能；命名空间帮助区分同名标识符，避免名称冲突。",
        "classroom_exercises": [
            "判断使用 cin、cout、string、sqrt 时分别需要包含哪些常见头文件。",
            "把一段使用 using namespace std; 的代码改写为显式使用 std:: 前缀的形式。",
        ],
        "next_lesson": "编辑、编译与调试：认识从编写源代码到运行程序的完整过程，并学会定位常见错误。",
        "sections": [
            {
                "heading": "一、为什么需要头文件",
                "paragraphs": [
                    "C++ 标准库已经提供了许多常用功能，例如输入输出、字符串处理和数学计算。我们不必自己从头实现这些功能，但要让程序知道需要使用哪些库功能。",
                    "#include 是预处理指令，用来包含指定头文件。例如 #include <iostream> 通常用于使用 cin 和 cout；#include <string> 用于使用 string 类型。",
                    "预处理指令以 # 开头，通常单独写在一行。尖括号 < > 常用于包含标准库头文件。头文件名称必须写正确，不能把 iostream 拼成 iostreams。",
                ],
                "code": "#include <iostream> // 提供标准输入输出功能\n#include <string>   // 提供 string 字符串类型\n\nint main() {\n    std::string name;       // 使用 string 保存姓名\n    std::cin >> name;       // 从标准输入读取\n    std::cout << name << '\\n'; // 输出姓名并换行\n    return 0;\n}",
            },
            {
                "heading": "二、常见标准库头文件",
                "paragraphs": [
                    "<iostream>：提供标准输入输出流对象，例如 std::cin、std::cout 和 std::cerr。",
                    "<string>：提供 std::string，用于保存和处理字符串。",
                    "<iomanip>：提供 setprecision、fixed 等格式控制工具，常用于控制小数输出。",
                    "<cmath>：提供 sqrt、abs 等常见数学函数。使用具体函数时要了解其参数和返回值类型。",
                    "不要为了方便而随意包含大量头文件。只包含当前程序实际需要的标准库头文件，有助于让代码更清楚。",
                ],
                "code": "#include <cmath>    // 数学函数，例如 sqrt\n#include <iomanip>  // 输出格式控制\n#include <iostream> // 输入输出\n\nint main() {\n    double x = 2.0;\n    std::cout << std::fixed << std::setprecision(2);\n    std::cout << std::sqrt(x) << '\\n'; // 输出 1.41\n    return 0;\n}",
            },
            {
                "heading": "三、什么是命名空间",
                "paragraphs": [
                    "不同的库或程序员可能会定义相同名字的对象或函数。命名空间就像给名字加上一个分类标签，让不同范围中的同名标识符可以区分开。",
                    "C++ 标准库的大部分名称位于 std 命名空间中。因此，标准输入输出对象可以写成 std::cin 和 std::cout，字符串类型可以写成 std::string。",
                    "双冒号 :: 是作用域解析运算符。在 std::cout 中，它表示使用 std 命名空间里的 cout。",
                ],
                "code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string city = \"Beijing\"; // std 命名空间中的 string\n    std::cout << city << '\\n';    // std 命名空间中的 cout\n    return 0;\n}",
            },
            {
                "heading": "四、using namespace std; 是什么",
                "paragraphs": [
                    "初学者经常在文件开头写 using namespace std;。这表示在当前作用域中使用 std 命名空间里的名称时，可以省略 std:: 前缀。",
                    "使用它以后，可以写 cout、cin 和 string，而不必每次都写 std::cout、std::cin 和 std::string。",
                    "但如果程序中自己定义的名称与 std 中的名称相同，就可能产生名称冲突。较大的项目通常更重视明确的命名空间边界。学习阶段应当看懂两种写法；在代码较长或名称可能冲突时，显式写 std:: 更清楚。",
                ],
                "code": "#include <iostream>\nusing namespace std; // 允许省略 std:: 前缀\n\nint main() {\n    int number = 10;\n    cout << number << '\\n'; // 等价于 std::cout\n    return 0;\n}",
            },
            {
                "heading": "五、完整例题：读取姓名并计算平方根",
                "paragraphs": [
                    "题目：输入一个不含空格的英文姓名和一个非负实数 x，输出姓名以及 x 的平方根，平方根保留三位小数。",
                    "分析：姓名使用 std::string，需要 <string>；输入输出使用 <iostream>；sqrt 和输出精度控制分别需要 <cmath>、<iomanip>。",
                    "本例使用显式 std:: 前缀，帮助我们看清每个名称来自标准命名空间。题目保证 x 大于等于 0。",
                ],
                "input": "Amy 2",
                "output": "Amy\n1.414",
                "code": "#include <cmath>\n#include <iomanip>\n#include <iostream>\n#include <string>\n\nint main() {\n    std::string name;\n    double x;\n    std::cin >> name >> x;\n\n    double answer = std::sqrt(x);\n    std::cout << name << '\\n';\n    std::cout << std::fixed << std::setprecision(3);\n    std::cout << answer << '\\n';\n    return 0;\n}",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "使用 cout 却忘记包含 <iostream>。",
                "why": "程序没有包含声明标准输入输出对象所需的头文件。",
                "fix": "在文件开头添加 #include <iostream>。",
            },
            {
                "mistake": "使用 string 却没有包含 <string>。",
                "why": "string 类型由 <string> 头文件提供。",
                "fix": "添加 #include <string>，并使用 std::string 或合适的 using 声明。",
            },
            {
                "mistake": "写成 std.cout 或 std/cout。",
                "why": "命名空间和名称之间使用的是双冒号 ::。",
                "fix": "写成 std::cout、std::cin 或 std::string。",
            },
            {
                "mistake": "把 #include 写进 main 函数内部。",
                "why": "预处理指令通常放在文件开头，不是普通的 C++ 执行语句。",
                "fix": "将需要的 #include 指令放在源文件开头。",
            },
            {
                "mistake": "认为 using namespace std; 是每个 C++ 程序必须写的内容。",
                "why": "它只是省略 std:: 前缀的一种写法，并不是语言运行的必需条件。",
                "fix": "理解显式 std:: 写法；代码较大时优先避免把整个命名空间引入全局作用域。",
            },
        ],
        "exercises": [
            {
                "id": "lesson04-ex1",
                "level": "基础",
                "prompt": "写一个程序，包含正确头文件，使用 std::cout 输出 Hello。",
                "input": "",
                "output": "Hello",
                "hint": "使用 #include <iostream>，并写 std::cout。",
            },
            {
                "id": "lesson04-ex2",
                "level": "基础",
                "prompt": "输入一个英文单词，使用 std::string 保存并原样输出。",
                "input": "algorithm",
                "output": "algorithm",
                "hint": "需要包含 <iostream> 和 <string>。",
            },
            {
                "id": "lesson04-ex3",
                "level": "提高一点",
                "prompt": "输入一个非负实数 x，使用 sqrt 计算平方根并保留两位小数。",
                "input": "5",
                "output": "2.24",
                "hint": "需要 <cmath>、<iomanip> 和 <iostream>，并使用 std::sqrt。",
            },
        ],
        "summary": [
            "#include 用于包含程序需要的头文件。",
            "<iostream> 提供标准输入输出，<string> 提供字符串类型。",
            "std 是 C++ 标准库常用的命名空间。",
            "std::name 使用作用域解析运算符访问命名空间中的名称。",
            "using namespace std; 可以省略前缀，但要注意名称冲突。",
        ],
        "mastery_check": [
            "我能说出 #include <iostream> 的主要作用。",
            "我知道使用 string 时需要包含 <string>。",
            "我能区分 std::cout 和 cout 的写法。",
            "我能解释双冒号 :: 的作用。",
            "我知道 using namespace std; 不是必须语句。",
            "我能根据使用的标准库功能选择头文件。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课侧重理解编译所需的头文件和命名空间，不绑定未经核验的洛谷题号或大纲页码。",
    }
]
