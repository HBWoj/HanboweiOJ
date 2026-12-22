"""Beginner lesson on std::string."""

STRING_LESSONS = [
    {
        "id": "beginner.cpp.string.lesson-01",
        "knowledge_point_id": "beginner.cpp.string",
        "title": "string 字符串：更方便地保存和处理文字",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [11],
            "knowledge": "使用 string 保存、访问和处理文本。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解字符和一维数组的基本概念。",
            "会使用 cin、cout 和循环。",
            "知道字符数组与 C 风格字符串需要注意容量和结束标记。",
        ],
        "objectives": [
            "认识 std::string 并能定义字符串变量。",
            "能使用 cin 读取单词，使用 getline 读取整行。",
            "能使用 size 或 length 获取字符串长度。",
            "能使用下标访问和修改字符串中的字符。",
            "能使用 + 和 += 拼接字符串，并比较字符串内容。",
            "理解字符串下标从 0 开始以及访问范围限制。",
            "能正确处理 cin 与 getline 混合输入时的换行问题。",
        ],
        "core_idea": "std::string 是 C++ 提供的字符串类型，可以方便地保存长度可变的文本，并提供长度、访问、拼接和比较等操作。使用时仍要检查下标范围。",
        "classroom_exercises": [
            "输入一个单词，输出它的长度和第一个字符。",
            "输入两个单词，拼接后输出，并判断它们是否相同。",
        ],
        "next_lesson": "函数定义与调用：把重复使用的操作封装成函数。",
        "sections": [
            {
                "heading": "一、认识 std::string",
                "paragraphs": [
                    "前面学习的字符数组需要自己留出结束标记的位置，容量也是固定的。C++ 的 std::string 使用起来更方便，可以保存长度变化的文本。",
                    "使用 string 前需要包含头文件 <string>。下面使用 std::string 写出完整类型名称，帮助理解它属于标准命名空间 std。",
                    "字符串变量可以像普通变量一样赋值和输出。",
                ],
                "code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string name = std::string(1, 'A') + 'l' + 'i' + 'c' + 'e';\n    std::cout << name << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "Alice",
            },
            {
                "heading": "二、读取单词和整行文字",
                "paragraphs": [
                    "cin >> word 会读取一个单词，遇到空格、制表符或换行就停止。若需要读取包含空格的一整行，可以使用 std::getline(std::cin, line)。",
                    "如果先用 cin >> 读取数字，再立即 getline，输入缓冲区中可能还留有上一行的换行符，getline 会读到这个换行并得到空字符串。",
                    "常见处理方法是在数字输入后使用 std::cin.ignore(...) 清除本行剩余内容，再调用 getline。下面示例用 numeric_limits 清除到换行符。",
                ],
                "code": "#include <iostream>\n#include <string>\n#include <limits>\n\nint main() {\n    int age;\n    std::cin >> age;\n    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\\n');\n    std::string sentence;\n    std::getline(std::cin, sentence);\n    std::cout << age << '\\n' << sentence << '\\n';\n    return 0;\n}",
                "input": "12\nHello C++ world",
                "output": "12\nHello C++ world",
            },
            {
                "heading": "三、获取长度和访问字符",
                "paragraphs": [
                    "可以使用 word.size() 或 word.length() 获取字符串中字符的数量。对于本课的普通 ASCII 示例，两者返回的长度就是字符个数。",
                    "字符串下标从 0 开始。若长度为 n，有效下标是 0 到 n-1；空字符串长度为 0，不能访问 word[0]。",
                    "遍历字符串时，常见写法是 for (std::size_t i = 0; i < word.size(); ++i)。为了让初学者更容易理解，也可以先学习用 int，但要确保下标范围正确。",
                ],
                "code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string word(4, 'c');\n    word[1] = 'o';\n    word[2] = 'd';\n    word[3] = 'e';\n    std::cout << word.size() << '\\n';\n    for (std::size_t i = 0; i < word.size(); ++i) {\n        std::cout << word[i] << ' ';\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "4\nc o d e",
            },
            {
                "heading": "四、拼接、修改和比较",
                "paragraphs": [
                    "使用 + 可以把两个字符串拼接起来，使用 += 可以把内容追加到已有字符串末尾。",
                    "可以使用 word[i] 访问字符，也可以在有效下标处修改字符。访问或修改前要确认字符串非空且下标没有越界。",
                    "使用 == 可以比较两个字符串的内容是否相同；使用 != 可以判断内容是否不同。字符串比较按字符序列规则进行，不是比较它们在内存中的位置。",
                ],
                "code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string first = std::string(1, 'H') + 'a' + 'n';\n    std::string second = std::string(1, 'b') + 'o' + 'w' + 'e' + 'i';\n    std::string full = first + second;\n    full += std::string(1, 'O') + 'J';\n    std::cout << full << '\\n';\n    std::cout << (first == second) << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "HanboweiOJ\n0",
            },
            {
                "heading": "五、字符串处理的边界与习惯",
                "paragraphs": [
                    "空字符串也是合法的 string，长度为 0。使用下标前要确认 size() 大于 0，并且下标小于 size()。",
                    "字符串长度与屏幕上看到的字符数量不总是相同，尤其涉及 UTF-8 中文文本时，一个汉字可能由多个字节组成。本课先用英文和数字建立基础操作概念。",
                    "竞赛题目会明确字符串输入格式。读单词用 cin，读整行用 getline；混合使用时要处理前一次输入留下的换行符。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "忘记包含 <string> 头文件。",
                "why": "std::string 的声明由标准库 string 头文件提供。",
                "fix": "使用 std::string 前写上 #include <string>。",
            },
            {
                "mistake": "以为 cin >> word 可以读取带空格的一整行。",
                "why": "格式化输入遇到空白字符就会停止。",
                "fix": "需要整行时使用 std::getline。",
            },
            {
                "mistake": "cin 读取数字后直接 getline，结果读到空行。",
                "why": "前一次输入留下的换行符可能被 getline 立即读取。",
                "fix": "按需使用 cin.ignore 清除本行剩余字符后再 getline。",
            },
            {
                "mistake": "认为字符串下标从 1 开始。",
                "why": "std::string 的下标从 0 开始。",
                "fix": "长度为 n 时，最后一个字符下标是 n-1。",
            },
            {
                "mistake": "空字符串时直接访问 word[0]。",
                "why": "空字符串没有有效字符下标。",
                "fix": "先检查 !word.empty() 或 word.size() > 0。",
            },
            {
                "mistake": "把字符串比较写成单个 =。",
                "why": "= 是赋值，== 才是比较内容是否相同。",
                "fix": "判断两个字符串是否相同使用 word1 == word2。",
            },
            {
                "mistake": "认为 size() 对 UTF-8 中文返回汉字个数。",
                "why": "std::string 的 size() 返回字节数量，不是 Unicode 字符数量。",
                "fix": "初学阶段区分字节和字符；处理中文字符需要进一步学习编码。",
            },
        ],
        "exercises": [
            {
                "id": "string-ex1",
                "level": "基础",
                "prompt": "输入一个不含空格的单词，输出它的长度。",
                "input": "program",
                "output": "7",
                "hint": "使用 std::string 保存，再输出 word.size()。",
            },
            {
                "id": "string-ex2",
                "level": "基础",
                "prompt": "输入两个不含空格的单词，将它们直接拼接后输出。",
                "input": "hello world",
                "output": "helloworld",
                "hint": "使用 first + second 得到拼接后的字符串。",
            },
            {
                "id": "string-ex3",
                "level": "提高一点",
                "prompt": "输入一行文字（可以包含空格），原样输出这一整行。",
                "input": "Hello information olympiad",
                "output": "Hello information olympiad",
                "hint": "使用 std::getline，而不是 cin >>。",
            },
        ],
        "summary": [
            "std::string 是 C++ 中方便处理文本的字符串类型。",
            "使用前包含 <string>，可通过 std::string 定义变量。",
            "cin >> 读取单词，getline 读取整行。",
            "size() 或 length() 可以获取字符串长度。",
            "字符串下标从 0 开始，访问前检查是否为空和是否越界。",
            "+ 和 += 可以拼接字符串，== 可以比较内容。",
            "std::string::size() 返回字节数，不一定等于中文字符个数。",
        ],
        "mastery_check": [
            "我能定义一个 std::string 变量。",
            "我能区分读取单词和读取整行。",
            "我知道 cin 与 getline 混合使用时可能需要清理换行符。",
            "我能使用 size() 获取字符串长度。",
            "我能使用下标访问字符串中的字符。",
            "我能使用 + 或 += 拼接字符串。",
            "我能使用 == 比较字符串内容。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课从 C 风格字符数组过渡到 std::string，讲解常用基础操作与输入边界。中文 UTF-8 字节长度问题仅作概念提醒，不要求初学阶段实现 Unicode 处理。",
    }
]
