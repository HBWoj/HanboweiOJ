"""Beginner lesson: ASCII character encoding."""

ASCII_LESSONS = [
    {
        "id": "beginner.math.ascii.lesson-01",
        "knowledge_point_id": "beginner.math.ascii",
        "title": "ASCII 编码：字符和整数之间的对应关系",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 50,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [17],
            "knowledge": "数学与计算机基础：理解字符与整数编码之间的对应关系。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "认识 char 和 int 两种基本数据类型。",
            "会使用字符常量和字符串。",
            "理解比较运算和简单的类型转换。",
        ],
        "objectives": [
            "理解字符在计算机中需要用整数编码表示。",
            "认识 ASCII 基本编码范围和常见字符编码位置。",
            "能使用 static_cast<int> 查看字符对应的编码值。",
            "能使用字符与数字字符之间的差值完成简单转换。",
            "理解 ASCII 与中文字符、UTF-8 等编码方式的区别。",
        ],
        "core_idea": "字符在计算机中并不是直接以图形保存，而是使用编码值表示；ASCII 为常见英文字符和控制字符规定了对应的整数编号。",
        "classroom_exercises": [
            "写出字符 'A'、'a'、'0' 对应的 ASCII 编码值。",
            "输入一个数字字符，例如 '7'，说明为什么 c-'0' 得到整数 7。",
        ],
        "next_lesson": "阶段复习：综合练习字符编码、字符数组和 string，再整理本阶段错题。",
        "sections": [
            {
                "heading": "一、字符为什么需要编码",
                "paragraphs": [
                    "计算机内部使用数字处理和保存信息。字母、数字字符和标点符号也需要先对应到整数编号，计算机才能存储和处理它们。",
                    "字符编码就是给字符规定编号的一套规则。ASCII 是一种经典字符编码，基本 ASCII 使用 7 位二进制，可以表示 0 到 127 共 128 个编号。",
                    "其中一部分编号用于控制功能，常见可显示字符主要位于 32 到 126。空格的编码是 32，数字字符和英文字母也都有固定编号。",
                ],
                "code": "",
            },
            {
                "heading": "二、常见 ASCII 编码范围",
                "paragraphs": [
                    "数字字符 '0' 到 '9' 的编码依次是 48 到 57；大写英文字母 'A' 到 'Z' 是 65 到 90；小写英文字母 'a' 到 'z' 是 97 到 122。",
                    "在 ASCII 中，同一组数字字符连续排列，同一组大写字母和小写字母也连续排列。因此可以利用字符之间的差值完成一些转换。",
                    "例如 'C' 的编码是 67，'A' 是 65，所以 'C'-'A' 的结果是 2，表示它比 'A' 向后偏移了 2 个位置。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    char upper = 'A';\n    char lower = 'a';\n    char digit = '0';\n    std::cout << static_cast<int>(upper) << '\\n';\n    std::cout << static_cast<int>(lower) << '\\n';\n    std::cout << static_cast<int>(digit) << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "65\n97\n48",
            },
            {
                "heading": "三、字符和整数之间的转换",
                "paragraphs": [
                    "char 变量保存一个字符值。把 char 转换为 int，可以查看它对应的编码数值；把一个合法编码值转换为 char，可以得到对应字符。",
                    "如果 c 是数字字符，例如 '7'，表达式 c-'0' 得到的是整数 7，而不是字符 '7'。这是因为数字字符的编码连续排列。",
                    "反过来，若整数 d 在 0 到 9 之间，表达式 '0'+d 可以得到对应的数字字符。使用前要确认 d 的范围合法。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    char c = '7';\n    int digit = c - '0'; // 字符 '7' 转换成整数 7\n    int value = 5;\n    char ch = static_cast<char>('0' + value); // 整数 5 转成字符 '5'\n    std::cout << digit << '\\n';\n    std::cout << ch << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "7\n5",
            },
            {
                "heading": "四、英文字母大小写转换",
                "paragraphs": [
                    "在基本 ASCII 中，大写字母和对应的小写字母之间相差 32。例如 'A' 的编码是 65，'a' 的编码是 97。",
                    "如果字符 c 是小写英文字母，可以使用 c-'a'+'A' 得到对应的大写字母；如果 c 是大写英文字母，可以使用 c-'A'+'a' 得到对应的小写字母。",
                    "转换前必须先判断字符是否处于对应字母范围。不要对数字、标点或任意字符直接套用大小写转换公式。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    char c;\n    std::cin >> c;\n    if (c >= 'a' && c <= 'z') {\n        c = c - 'a' + 'A'; // 小写转大写\n    }\n    std::cout << c << '\\n';\n    return 0;\n}",
                "input": "g",
                "output": "G",
            },
            {
                "heading": "五、ASCII 的范围和中文字符",
                "paragraphs": [
                    "ASCII 主要覆盖基本英文字符、数字、标点和控制字符。它不能单独表示汉字等大量其他语言字符。",
                    "现代文本常使用 UTF-8 等 Unicode 编码。一个中文字符在 UTF-8 中通常由多个字节表示，因此不能把任意 UTF-8 字节都当作一个完整 char 字符来处理。",
                    "本课的编码差值公式只用于基本 ASCII 字符范围。处理中文文本时，应使用支持 Unicode 的文本处理方法，不能套用 'A'、'0' 的偏移规则。",
                ],
                "code": "",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把字符 '7' 当成整数 7。",
                "why": "字符 '7' 保存的是编码值，整数 7 是数值本身，两者类型和用途不同。",
                "fix": "需要数值时使用 c-'0'，并先确认 c 是 '0' 到 '9' 之间的字符。",
            },
            {
                "mistake": "输出 char 时误以为会输出它的 ASCII 数值。",
                "why": "cout 输出 char 时会把它作为字符显示。",
                "fix": "需要查看编码值时，使用 static_cast<int>(c)。",
            },
            {
                "mistake": "对任意字符都直接加减 32 进行大小写转换。",
                "why": "只有基本 ASCII 英文字母具有对应的连续编码范围。",
                "fix": "先判断字符是否位于 'a' 到 'z' 或 'A' 到 'Z' 范围内。",
            },
            {
                "mistake": "认为 ASCII 可以表示所有中文字符。",
                "why": "基本 ASCII 只有 128 个编号，无法覆盖中文等大量字符。",
                "fix": "认识 UTF-8 等 Unicode 编码，避免把多字节文本当成单个 ASCII 字符。",
            },
            {
                "mistake": "把任意整数转换为 char 后就认为一定是有效可显示字符。",
                "why": "并不是每个整数编号都对应可显示字符，部分编号属于控制字符或超出 ASCII 范围。",
                "fix": "只有在题目保证编码范围合法时，才按 ASCII 规则转换。",
            },
        ],
        "exercises": [
            {
                "id": "ascii-ex1",
                "level": "基础",
                "prompt": "字符 'A'、'a' 和 '0' 的 ASCII 编码值分别是多少？",
                "input": "",
                "output": "65 97 48",
                "hint": "使用 static_cast<int>(c) 查看字符编码。",
            },
            {
                "id": "ascii-ex2",
                "level": "基础",
                "prompt": "若 char c='8'，表达式 c-'0' 的结果是多少？",
                "input": "",
                "output": "8",
                "hint": "数字字符的编码连续排列。",
            },
            {
                "id": "ascii-ex3",
                "level": "提高一点",
                "prompt": "输入一个基本 ASCII 小写英文字母，将它转换成对应的大写字母并输出。",
                "input": "m",
                "output": "M",
                "hint": "先判断字符范围，再使用 c-'a'+'A'。",
            },
        ],
        "summary": [
            "字符编码把字符对应到整数编号，ASCII 基本编码范围为 0 到 127。",
            "数字字符 '0' 到 '9' 的编码连续，大写和小写英文字母也分别连续。",
            "static_cast<int>(c) 可以查看 char 对应的编码值。",
            "数字字符转整数使用 c-'0'，整数转数字字符可使用 '0'+d。",
            "大小写转换前要检查字符范围；ASCII 不能表示所有中文字符。",
        ],
        "mastery_check": [
            "我能解释字符编码的作用。",
            "我知道基本 ASCII 的编码范围。",
            "我能说出 '0'、'A' 和 'a' 的编码值。",
            "我能区分字符 '7' 和整数 7。",
            "我能正确完成数字字符转换和英文字母大小写转换。",
            "我知道 ASCII 与 UTF-8 的适用范围不同。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课只讨论基本 ASCII 字符和英文字符转换。题目尚未逐题核验前不绑定洛谷题号；中文文本处理应单独介绍 Unicode 与 UTF-8，不能用 ASCII 偏移公式处理。",
    }
]
