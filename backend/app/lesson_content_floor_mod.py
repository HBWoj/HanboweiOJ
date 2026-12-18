"""Beginner lesson: floor division, modulo, and periodicity."""

FLOOR_MOD_LESSONS = [
    {
        "id": "beginner.math.floor_mod.lesson-01",
        "knowledge_point_id": "beginner.math.floor_mod",
        "title": "取整与模运算：理解负数余数和周期",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [16],
            "knowledge": "数学基础：理解向下取整、余数和周期性。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及有基础的初学者",
        "prerequisites": [
            "理解整数除法和取余运算。",
            "知道 C++ 整数除法会舍弃小数部分。",
            "会使用 if 判断和 long long 类型。",
        ],
        "objectives": [
            "区分数学上的向下取整与 C++ 整数除法向零截断。",
            "理解 C++ 的除法和取余满足的关系式。",
            "能把负余数规范化为非负余数。",
            "能使用模运算处理周期和循环下标。",
            "能根据除数范围安全编写 floor division 和 modulo 代码。",
        ],
        "core_idea": "C++ 整数除法对商向 0 截断，负数的结果可能不同于数学上的向下取整；当需要非负余数或周期位置时，要明确除数为正并按规则规范化余数。",
        "classroom_exercises": [
            "分别计算 C++ 中 -7 / 3、-7 % 3，并验证 a=(a/b)*b+a%b。",
            "把 -1、-2、-7 对 5 取模规范化到 0 到 4 的范围内。",
        ],
        "next_lesson": "最大公约数：使用欧几里得算法求两个整数的最大公约数。",
        "sections": [
            {
                "heading": "一、向下取整和向零截断不是一回事",
                "paragraphs": [
                    "数学上的向下取整，是取不大于原数的最大整数。例如 floor(7/3)=2，而 floor(-7/3)=-3。",
                    "C++ 的整数除法会向 0 截断，也就是直接舍弃小数部分。因此 7/3 的结果是 2，-7/3 的结果也是 -2。",
                    "正数情况下，向下取整和向零截断的结果相同；负数情况下，两者可能相差 1。写题时必须先弄清楚题目需要哪一种规则。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    std::cout << 7 / 3 << '\\n';   // 2\n    std::cout << -7 / 3 << '\\n';  // -2，向 0 截断\n    return 0;\n}",
                "input": "",
                "output": "2\n-2",
            },
            {
                "heading": "二、C++ 的余数规则",
                "paragraphs": [
                    "C++ 的整数除法和取余满足 a = (a / b) * b + a % b，其中 b 不能为 0。",
                    "例如 -7 / 3 的商是 -2，因此 -7 % 3 是 -1，因为 -7 = (-2)×3 + (-1)。",
                    "在 C++ 中，非零余数的符号与被除数相同。因此负数取余时，结果可能是负数；不能默认余数一定在 0 到 b-1 之间。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int a = -7;\n    int b = 3;\n    std::cout << a / b << '\\n'; // -2\n    std::cout << a % b << '\\n'; // -1\n    std::cout << (a / b) * b + a % b << '\\n'; // -7\n    return 0;\n}",
                "input": "",
                "output": "-2\n-1\n-7",
            },
            {
                "heading": "三、把余数规范化到非负范围",
                "paragraphs": [
                    "有些题目要求余数必须在 [0,m) 范围内，也就是从 0 到 m-1。此时通常要求 m>0。",
                    "先计算 r = a % m。如果 r 是负数，就给它加上 m；因为 C++ 的余数绝对值小于 m，所以加一次就能让 r 落入 [0,m) 范围。",
                    "例如 -7 对 5 取余，C++ 得到 -2；加上 5 后得到 3。数学上 -7 = (-2)×5 + 3，非负余数就是 3。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    long long a, m;\n    std::cin >> a >> m; // 题目保证 m > 0\n    long long r = a % m;\n    if (r < 0) {\n        r += m; // 规范化到 [0,m)\n    }\n    std::cout << r << '\\n';\n    return 0;\n}",
                "input": "-7 5",
                "output": "3",
            },
            {
                "heading": "四、模运算与周期性",
                "paragraphs": [
                    "模运算经常用来描述周期。例如一周有 7 天，若把星期一记作 0，向后移动 k 天后的位置可以用 k % 7 表示。",
                    "数组循环访问时，也常用下标对数组长度取模，使位置在 0 到 n-1 之间循环。但如果计算结果可能为负数，就要先规范化余数。",
                    "使用周期公式时，要确认周期长度为正数，并且明确题目把起点编号为 0 还是 1。不同编号约定会影响最终答案。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int start = 0; // 星期一编号为 0\n    int days = 10;\n    int weekday = (start + days) % 7;\n    std::cout << weekday << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3",
            },
            {
                "heading": "五、需要数学向下取整时怎么办",
                "paragraphs": [
                    "如果题目明确要求对正除数 b 向下取整，可以先计算 C++ 的商 q=a/b 和余数 r=a%b。若 r<0，说明 a 为负且不能整除 b，向下取整的商要再减 1。",
                    "例如 a=-7、b=3，C++ 得到 q=-2、r=-1。因为余数为负，所以数学上的 floor(-7/3) 是 q-1，也就是 -3。",
                    "本课的这个修正公式假设 b>0。若除数也可能为负，需要重新推导符号规则，不能不加判断地直接套用。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    long long a, b;\n    std::cin >> a >> b; // 题目保证 b > 0\n    long long q = a / b;\n    long long r = a % b;\n    if (r < 0) {\n        --q; // 从向 0 截断修正为向下取整\n    }\n    std::cout << q << '\\n';\n    return 0;\n}",
                "input": "-7 3",
                "output": "-3",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "认为 C++ 的 -7 / 3 等于 -3。",
                "why": "C++ 整数除法向 0 截断，结果是 -2；数学向下取整才是 -3。",
                "fix": "负数除法先判断题目需要向 0 截断还是数学向下取整。",
            },
            {
                "mistake": "认为 C++ 的余数一定非负。",
                "why": "C++ 非零余数的符号与被除数相同，-7 % 3 的结果是 -1。",
                "fix": "需要非负余数时，先确认模数 m>0，再把负余数加上 m。",
            },
            {
                "mistake": "模数可能为 0 时仍然执行取余。",
                "why": "整数除法和取余都不能以 0 为除数。",
                "fix": "根据题目约束保证模数非零；需要非负余数时通常要求 m>0。",
            },
            {
                "mistake": "使用周期公式时忽略编号从 0 还是从 1 开始。",
                "why": "相同的移动步数在不同起点编号下，答案可能相差 1。",
                "fix": "先明确起点编号和周期长度，再写出取模公式。",
            },
            {
                "mistake": "把适用于正除数的 floor division 修正直接用于负除数。",
                "why": "除数符号改变后，余数和商的修正规则也需要重新分析。",
                "fix": "本课公式只在 b>0 时使用；其他情况应先推导完整规则。",
            },
        ],
        "exercises": [
            {
                "id": "floor-mod-ex1",
                "level": "基础",
                "prompt": "在 C++ 中，-7 / 3 和 -7 % 3 的结果分别是多少？",
                "input": "",
                "output": "-2 和 -1",
                "hint": "C++ 整数除法向 0 截断，余数与被除数同号。",
            },
            {
                "id": "floor-mod-ex2",
                "level": "基础",
                "prompt": "把 -8 对 5 取模，规范化到 [0,5) 范围后结果是多少？",
                "input": "",
                "output": "2",
                "hint": "先得到 C++ 余数，再在余数为负时加上 5。",
            },
            {
                "id": "floor-mod-ex3",
                "level": "提高一点",
                "prompt": "输入整数 a 和正整数 b，输出数学意义上的 floor(a/b)。约束：-10^12 <= a <= 10^12，1 <= b <= 10^12。",
                "input": "-7 3",
                "output": "-3",
                "hint": "先求 C++ 的商和余数；如果余数小于 0，商减 1。",
            },
        ],
        "summary": [
            "C++ 整数除法向 0 截断，负数时可能不同于数学向下取整。",
            "C++ 满足 a=(a/b)*b+a%b，除数不能为 0。",
            "C++ 的非零余数与被除数同号，因此负数取余可能得到负数。",
            "模数 m>0 时，若 a%m 为负数，就加上 m 规范化到 [0,m)。",
            "周期计算要明确周期长度和编号起点；floor division 修正要遵守除数为正的前提。",
        ],
        "mastery_check": [
            "我能区分向下取整和向 0 截断。",
            "我能算出负数在 C++ 中的商和余数。",
            "我能用关系式验证商和余数。",
            "我能把负余数规范化到 [0,m) 范围。",
            "我能用取模表达简单周期问题。",
            "我知道本课 floor division 修正规则要求除数为正。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课重点是负数除法和余数规则，所有 floor division 修正示例均明确要求 b>0。题目尚未逐题核验前不绑定洛谷题号；复杂模运算和数论应用留待后续专题。",
    }
]
