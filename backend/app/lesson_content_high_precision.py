"""Beginner lesson on high-precision non-negative integer arithmetic."""

HIGH_PRECISION_LESSONS = [
    {
        "id": "beginner.algorithm.high_precision.lesson-01",
        "knowledge_point_id": "beginner.algorithm.high_precision",
        "title": "高精度整数运算：用字符串处理超出内置类型范围的整数",
        "stage": "beginner",
        "difficulty": 4,
        "duration_minutes": 75,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [16],
            "knowledge": "高精度整数加法、减法、乘法，以及高精度整数除以单精度整数的商和余数。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握循环、数组或字符串及基本整数运算的学生",
        "prerequisites": [
            "会使用 for 循环和数组或 string。",
            "理解十进制数位、进位和借位。",
            "知道 int 与 long long 都有表示范围上限。",
            "能按从高位到低位或从低位到高位的顺序遍历字符串。",
        ],
        "objectives": [
            "理解为什么超出 long long 范围的整数不能直接存入内置整数类型。",
            "掌握用字符串保存非负高精度整数的基本方法。",
            "能实现高精度非负整数加法并正确处理连续进位。",
            "能在被减数不小于减数的前提下实现高精度减法并正确处理借位。",
            "能实现高精度整数乘以小整数，以及高精度整数除以正单精度整数。",
            "能处理零值、前导零、位数不同和余数等边界，并估算算法复杂度。",
        ],
        "core_idea": "当整数位数超过内置类型范围时，可以把十进制数字保存为字符串，按位模拟竖式运算。加法从低位向高位传播进位，减法传播借位，乘法维护进位，除法从高位向低位维护余数。",
        "classroom_exercises": [
            "手算 999999999999 + 1，并逐位标出进位如何连续传播。",
            "手算 1000000000 - 1，说明为什么结果需要删除多余的前导零。",
            "用 123456789 ÷ 7 演示从高位向低位逐位除法，并验证“被除数 = 商 × 除数 + 余数”。",
        ],
        "next_lesson": "进制与数制转换：理解二进制、八进制和十六进制。",
        "sections": [
            {
                "heading": "一、为什么需要高精度整数",
                "paragraphs": [
                    "int 和 long long 能保存的整数范围是有限的。若题目允许的整数有几十位甚至几百位，就不能把整个数直接读入 long long。",
                    "本课把非负十进制整数保存为 string。字符串的每个字符代表一位数字；需要计算时，再把字符转换为 0 到 9 的整数。",
                    "本课先讨论非负整数。若题目允许负数，需要额外处理符号，不能直接把下面的非负数算法原样套用。",
                    "为了让算法更容易验证，先约定输入是合法的十进制数字串；输出时统一去掉多余前导零，但至少保留一个 0。",
                ],
            },
            {
                "heading": "二、高精度加法：从低位向高位处理进位",
                "paragraphs": [
                    "把两个数字的个位对齐，从字符串末尾开始相加。每一位计算 a_digit + b_digit + carry，当前位结果是 sum % 10，新的进位是 sum / 10。",
                    "两个数字位数不同时，较短数字缺少的高位按 0 处理。循环结束后，如果仍有进位，还要把它追加到结果中。",
                    "下面程序把结果按低位到高位暂存，最后反转得到正常书写顺序。时间复杂度为 O(max(n,m))，其中 n、m 是两个输入串的长度。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n#include <string>\n\nint main() {\n    std::string a, b;\n    std::cin >> a >> b;\n\n    std::string result;\n    int i = static_cast<int>(a.size()) - 1;\n    int j = static_cast<int>(b.size()) - 1;\n    int carry = 0;\n\n    while (i >= 0 || j >= 0 || carry > 0) {\n        int sum = carry;\n        if (i >= 0) sum += a[i--] - '0';\n        if (j >= 0) sum += b[j--] - '0';\n        result.push_back(static_cast<char>('0' + sum % 10));\n        carry = sum / 10;\n    }\n\n    if (result.empty()) result = \"0\";\n    std::reverse(result.begin(), result.end());
    std::size_t first = result.find_first_not_of('0');
    if (first == std::string::npos) {
        result = "0";
    } else {
        result.erase(0, first);
    }
    std::cout << result << '\\n';\n    return 0;\n}",
                "input": "000999999999999 0001",
                "output": "1000000000000",
            },
            {
                "heading": "三、高精度减法：从低位向高位处理借位",
                "paragraphs": [
                    "本节先限定被减数 a 不小于减数 b，且两个输入都是非负整数。把两个数的个位对齐，从低位开始计算 a_digit - b_digit - borrow。",
                    "如果当前位小于 0，就向更高位借 1：当前位加 10，并把 borrow 设为 1；否则 borrow 设为 0。",
                    "减法结束后，暂存结果仍是低位在前。反转前要删除结果末尾多余的 0，因为它们在正常书写顺序中对应前导零。若结果全为零，必须保留一个 0。",
                    "时间复杂度为 O(max(n,m))。如果题目不保证 a >= b，应先比较两个数并单独处理结果符号。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n#include <string>\n\nint main() {\n    std::string a, b;\n    std::cin >> a >> b; // 保证 a >= b\n\n    std::string result;\n    int i = static_cast<int>(a.size()) - 1;\n    int j = static_cast<int>(b.size()) - 1;\n    int borrow = 0;\n\n    while (i >= 0) {\n        int digit = (a[i] - '0') - borrow;\n        if (j >= 0) digit -= b[j] - '0';\n        if (digit < 0) {\n            digit += 10;\n            borrow = 1;\n        } else {\n            borrow = 0;\n        }\n        result.push_back(static_cast<char>('0' + digit));\n        --i;\n        --j;\n    }\n\n    while (result.size() > 1 && result.back() == '0') {\n        result.pop_back();\n    }\n    std::reverse(result.begin(), result.end());\n    std::cout << result << '\\n';\n    return 0;\n}",
                "input": "1000000000 1",
                "output": "999999999",
            },
            {
                "heading": "四、高精度整数乘以小整数",
                "paragraphs": [
                    "把高精度整数的每一位与小整数相乘，再加上上一位留下的进位。设当前数字为 d、乘数为 k、进位为 carry，则 current = d * k + carry。",
                    "当前位写入 current % 10，新的进位为 current / 10。所有数字位处理完后，进位可能还有多位，需要用循环逐位追加，不能只追加一次。",
                    "本课把小整数限制为 0 到 10000，以保证中间计算可以安全地使用 long long。若乘数范围更大，应重新估算中间值上限。",
                    "时间复杂度为 O(n)，n 是高精度整数的位数。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n#include <string>\n\nint main() {\n    std::string a;\n    int k;\n    std::cin >> a >> k; // 假设 0 <= k <= 10000\n\n    std::string result;\n    long long carry = 0;\n    for (int i = static_cast<int>(a.size()) - 1; i >= 0; --i) {\n        long long current = (a[i] - '0') * 1LL * k + carry;\n        result.push_back(static_cast<char>('0' + current % 10));\n        carry = current / 10;\n    }\n    while (carry > 0) {\n        result.push_back(static_cast<char>('0' + carry % 10));\n        carry /= 10;\n    }\n    if (result.empty()) result = \"0\";\n    while (result.size() > 1 && result.back() == '0') {\n        result.pop_back();\n    }\n    std::reverse(result.begin(), result.end());\n    std::cout << result << '\\n';\n    return 0;\n}",
                "input": "123456789 9",
                "output": "1111111101",
            },
            {
                "heading": "五、高精度整数除以正单精度整数",
                "paragraphs": [
                    "除法与前面几种运算的方向不同：从被除数最高位开始，逐位把数字加入当前余数。设当前余数为 r、下一位数字为 d，则 current = r * 10 + d。",
                    "当前商位是 current / divisor，新的余数是 current % divisor。因为上一轮余数小于 divisor，所以当前商位一定在 0 到 9 之间。",
                    "处理完所有位后，得到的商可能有前导零，需要删除；最终余数必须满足 0 <= remainder < divisor。",
                    "本节要求 divisor 是正整数。若除数为 0，除法没有定义，程序必须依据题目约束拒绝或避免这种输入。时间复杂度为 O(n)。",
                ],
                "code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string a;\n    int divisor;\n    std::cin >> a >> divisor; // 假设 divisor > 0\n\n    std::string quotient;\n    long long remainder = 0;\n    for (char ch : a) {\n        long long current = remainder * 10 + (ch - '0');\n        quotient.push_back(static_cast<char>('0' + current / divisor));\n        remainder = current % divisor;\n    }\n\n    std::size_t first = quotient.find_first_not_of('0');\n    if (first == std::string::npos) {\n        quotient = \"0\";\n    } else {\n        quotient.erase(0, first);\n    }\n    std::cout << quotient << ' ' << remainder << '\\n';\n    return 0;\n}",
                "input": "123456789 7",
                "output": "17636684 1",
            },
            {
                "heading": "六、统一检查高精度运算",
                "paragraphs": [
                    "加法要检查连续进位，例如 999 + 1；减法要检查连续借位，例如 1000 - 1；乘法要检查乘数为 0、为 1 和进位多位的情况；除法要检查商含前导零以及余数为 0 的情况。",
                    "高精度运算通常按位扫描一次，因此时间复杂度与数字位数成正比；保存结果需要与位数成正比的额外空间。",
                    "输入若可能包含前导零，输出前应统一规范化。不要把字符串转换成 long long 后再计算，否则会重新遇到范围上限问题。",
                    "除法结果可用恒等式验证：被除数 = 商 × 除数 + 余数，并且余数必须小于除数。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把几十位的数字读入 long long。",
                "why": "内置整数类型有固定范围，超出范围后不能保存正确数值。",
                "fix": "把数字作为字符串读取，按十进制数位模拟运算。",
            },
            {
                "mistake": "加法结束后忘记处理最后一次进位。",
                "why": "最高位相加仍可能产生新的更高位。",
                "fix": "循环条件包含 carry > 0，直到进位完全消失。",
            },
            {
                "mistake": "减法时没有明确 a >= b 的前提。",
                "why": "逐位借位算法这里只处理非负结果；被减数更小时还需要比较和符号处理。",
                "fix": "先确认题目保证 a >= b；否则先比较绝对值并单独处理符号。",
            },
            {
                "mistake": "输出时保留多余前导零，或把结果 0 全部删掉。",
                "why": "字符串反转后，多余的零位于结果末尾；但数值零仍必须表示为一个字符 0。",
                "fix": "删除多余零时始终保留至少一位。",
            },
            {
                "mistake": "高精度乘法只追加一次进位。",
                "why": "乘以较大的小整数时，最后的进位可能不止一位。",
                "fix": "使用 while (carry > 0) 循环逐位追加进位。",
            },
            {
                "mistake": "高精度除法从个位开始处理。",
                "why": "竖式除法必须从最高位开始，当前余数依赖已经处理的高位。",
                "fix": "从字符串开头向末尾扫描，并维护 remainder。",
            },
            {
                "mistake": "除法没有检查除数为正数或余数范围。",
                "why": "除数为 0 无定义；正确的逐位除法每一步都应满足余数小于除数。",
                "fix": "依据题目保证 divisor > 0，并检查 0 <= remainder < divisor。",
            },
        ],
        "exercises": [
            {
                "id": "high-precision-ex1",
                "level": "基础",
                "prompt": "输入两个非负整数数字串 a 和 b，输出它们的和。数字串长度不超过 1000。",
                "input": "999999999999 1",
                "output": "1000000000000",
                "hint": "从右向左逐位相加，维护 carry；结束后不要漏掉最后的进位。",
            },
            {
                "id": "high-precision-ex2",
                "level": "基础",
                "prompt": "输入一个非负整数数字串 a 和一个 0 到 10000 的整数 k，输出 a*k。",
                "input": "123456789 9",
                "output": "1111111101",
                "hint": "从个位开始计算 digit*k+carry，并循环处理最后的进位。",
            },
            {
                "id": "high-precision-ex3",
                "level": "提高一点",
                "prompt": "输入一个非负整数数字串 a 和一个正整数 d，输出 a 除以 d 的商和余数。",
                "input": "123456789 7",
                "output": "17636684 1",
                "hint": "从最高位开始，使用 current=remainder*10+digit 更新商位和余数。",
            },
        ],
        "summary": [
            "超出内置整数范围的十进制整数可以用字符串保存。",
            "高精度加法从低位向高位处理进位。",
            "高精度减法从低位向高位处理借位，并明确结果非负的前提。",
            "高精度整数乘以小整数时，每一位都要处理进位，最后可能还有多位进位。",
            "高精度整数除以正单精度整数时，从最高位向低位处理并维护余数。",
            "输出前规范化前导零，数值为零时必须保留一个 0。",
            "逐位算法通常为 O(n) 时间和 O(n) 额外空间。",
        ],
        "mastery_check": [
            "我能解释为什么超长整数不能直接存入 long long。",
            "我能手工演示加法进位和减法借位。",
            "我能写出高精度加法并处理最后的进位。",
            "我能在 a >= b 的前提下实现高精度减法。",
            "我能实现高精度整数乘以小整数并处理多位进位。",
            "我能从高位到低位实现高精度除以正整数。",
            "我会检查零值、前导零、不同位数和除法余数边界。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课严格限定非负十进制整数；减法示例要求被减数不小于减数，乘数限定在 0 到 10000，除数必须为正。负数高精度、两个高精度整数相乘和高精度整数相除暂不在本课范围内。洛谷题号待逐题核验。",
    }
]
