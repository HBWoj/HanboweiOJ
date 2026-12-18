"""Beginner lesson: greatest common divisor and Euclid's algorithm."""

GCD_LESSONS = [
    {
        "id": "beginner.math.gcd.lesson-01",
        "knowledge_point_id": "beginner.math.gcd",
        "title": "最大公约数：欧几里得算法",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [16],
            "knowledge": "数学基础：使用欧几里得算法求最大公约数。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及有基础的初学者",
        "prerequisites": [
            "理解因数、倍数和整除。",
            "会使用整数取余运算。",
            "能编写 while 循环。",
        ],
        "objectives": [
            "理解最大公约数是两个整数的最大正公因数。",
            "能使用枚举因数的方法理解最大公约数。",
            "理解欧几里得算法 gcd(a,b)=gcd(b,a%b) 的基本依据。",
            "能编写循环版欧几里得算法。",
            "能使用最大公约数计算最小公倍数，并检查数据范围。",
        ],
        "core_idea": "两个整数的公约数集合，与较小问题 (b, a mod b) 的公约数集合相同；反复取余直到余数为 0，最后一个非零余数就是最大公约数。",
        "classroom_exercises": [
            "列出 12 和 18 的正因数，找出它们的最大公约数。",
            "手工执行 gcd(48,18)，记录每轮的 a、b 和余数。",
        ],
        "next_lesson": "筛法：使用埃氏筛快速找出一定范围内的所有质数。",
        "sections": [
            {
                "heading": "一、什么是最大公约数",
                "paragraphs": [
                    "如果一个正整数同时整除两个整数，那么它就是这两个整数的公因数。所有正公因数中最大的一个，叫作最大公约数，常用 gcd 表示。",
                    "例如，12 的正因数有 1、2、3、4、6、12；18 的正因数有 1、2、3、6、9、18。它们的公因数有 1、2、3、6，因此 gcd(12,18)=6。",
                    "最大公约数常用于约分、最小公倍数、周期对齐和整数比例化简等问题。",
                ],
                "code": "",
            },
            {
                "heading": "二、从枚举理解最大公约数",
                "paragraphs": [
                    "一种直接方法是从 1 开始检查每个正整数 d，若 a % d == 0 且 b % d == 0，就说明 d 是公因数。",
                    "把所有公因数中最大的一个记录下来，就能得到最大公约数。这个方法容易理解，但当 a、b 很大时，需要检查很多候选数。",
                    "更高效的方法是利用余数关系，把原问题转换成规模更小的问题，这就是欧几里得算法。",
                ],
                "code": "",
            },
            {
                "heading": "三、欧几里得算法的核心",
                "paragraphs": [
                    "设 a >= b > 0。若 a = q×b + r，那么 a 和 b 的任意公因数也一定整除 r；反过来，b 和 r 的任意公因数也一定整除 a。",
                    "因此，a 和 b 的公约数集合与 b 和 r 的公约数集合相同，也就是 gcd(a,b)=gcd(b,a%b)。",
                    "不断把 (a,b) 替换成 (b,a%b)，当 b 变成 0 时，a 就是最大公约数。每一步的第二个数都会变小，因此算法一定会结束。",
                ],
                "code": "#include <iostream>\n\nlong long gcd_value(long long a, long long b) {\n    if (a < 0) a = -a;\n    if (b < 0) b = -b;\n    while (b != 0) {\n        long long r = a % b;\n        a = b;\n        b = r;\n    }\n    return a;\n}\n\nint main() {\n    long long a, b;\n    std::cin >> a >> b;\n    std::cout << gcd_value(a, b) << '\\n';\n    return 0;\n}",
                "input": "48 18",
                "output": "6",
            },
            {
                "heading": "四、用最大公约数计算最小公倍数",
                "paragraphs": [
                    "最小公倍数 lcm 是能同时被两个整数整除的最小正整数。对正整数 a、b，有 a×b = gcd(a,b)×lcm(a,b)。",
                    "因此可以使用 lcm(a,b) = a/gcd(a,b)×b 计算。先除再乘，通常比先算 a×b 更不容易发生中间结果溢出。",
                    "如果 a 或 b 为 0，最小公倍数按常见编程约定为 0；计算时要先处理 gcd 为 0 的特殊情况，避免除以 0。",
                ],
                "code": "#include <iostream>\n\nlong long gcd_value(long long a, long long b) {\n    while (b != 0) {\n        long long r = a % b;\n        a = b;\n        b = r;\n    }\n    return a;\n}\n\nint main() {\n    long long a, b;\n    std::cin >> a >> b;\n    long long g = gcd_value(a, b);\n    long long lcm = (g == 0 ? 0 : a / g * b);\n    std::cout << g << ' ' << lcm << '\\n';\n    return 0;\n}",
                "input": "12 18",
                "output": "6 36",
            },
            {
                "heading": "五、边界和数据范围",
                "paragraphs": [
                    "当一个数为 0、另一个数为正数时，gcd(0,b)=|b|；当两个数都是 0 时，很多编程库约定 gcd(0,0)=0。具体题目仍要按题意处理。",
                    "本课示例假设输入绝对值不超过 10^12，因此取相反数不会超出 long long。若输入可能达到 long long 最小值，不能直接用 a=-a，需要更谨慎的处理方式。",
                    "最小公倍数可能比输入的两个数大很多。即使使用先除后乘，也要根据题目范围检查最终结果是否能放进 long long。",
                ],
                "code": "",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "欧几里得算法中把 a 和 b 更新顺序写错。",
                "why": "下一轮需要使用旧的 b 和旧的 a%b；若先覆盖了 b，可能丢失所需数据。",
                "fix": "先把余数保存到 r，再执行 a=b、b=r。",
            },
            {
                "mistake": "循环条件写成 b > 1。",
                "why": "当 b 等于 1 时，算法仍然需要继续处理并正确返回 1。",
                "fix": "使用 while (b != 0)，当余数为 0 时结束。",
            },
            {
                "mistake": "计算最小公倍数时先做 a*b。",
                "why": "乘积可能先溢出，即使最终除以 gcd 后结果能够放进目标类型。",
                "fix": "使用 a / gcd(a,b) * b，并继续检查最终乘积范围。",
            },
            {
                "mistake": "没有处理 gcd 为 0 的情况就计算最小公倍数。",
                "why": "当 a 和 b 都为 0 时，gcd 按常见约定为 0，不能再用它作除数。",
                "fix": "先判断 gcd 是否为 0；若为 0，按题目约定输出 lcm 为 0。",
            },
            {
                "mistake": "对可能为 long long 最小值的负数直接取相反数。",
                "why": "最小负数的绝对值可能无法由同一个有符号整数类型表示。",
                "fix": "确认题目范围；若允许达到类型边界，需要使用更安全的绝对值处理方式。",
            },
        ],
        "exercises": [
            {
                "id": "gcd-ex1",
                "level": "基础",
                "prompt": "求 12 和 18 的最大公约数。",
                "input": "",
                "output": "6",
                "hint": "列出两个数的正因数，找出最大的公共因数。",
            },
            {
                "id": "gcd-ex2",
                "level": "基础",
                "prompt": "使用欧几里得算法计算 gcd(48,18)。",
                "input": "",
                "output": "6",
                "hint": "依次计算 48%18、18%12、12%6。",
            },
            {
                "id": "gcd-ex3",
                "level": "提高一点",
                "prompt": "输入两个非负整数 a、b，输出它们的最大公约数和最小公倍数。约束：0 <= a,b <= 10^12；若其中一个为 0，最小公倍数输出 0。",
                "input": "12 18",
                "output": "6 36",
                "hint": "先求 gcd，再用 a/gcd*b 计算 lcm，并处理 gcd 为 0 的情况。",
            },
        ],
        "summary": [
            "最大公约数是两个整数最大的正公因数。",
            "欧几里得算法使用 gcd(a,b)=gcd(b,a%b) 反复缩小问题。",
            "当第二个数变成 0 时，第一个数就是最大公约数。",
            "最小公倍数可以用 a/gcd(a,b)*b 计算。",
            "需要处理 0、负数和数据范围，避免除以 0 与整数溢出。",
        ],
        "mastery_check": [
            "我能解释最大公约数的含义。",
            "我能说出欧几里得算法的余数关系。",
            "我能手工执行一次欧几里得算法。",
            "我能写出循环版 gcd 函数。",
            "我知道如何利用 gcd 计算 lcm。",
            "我会检查 0、负数和中间乘积的边界。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课示例限定输入绝对值在 10^12 以内，以便安全展示取绝对值。题目尚未逐题核验前不绑定洛谷题号；大量质数判定和筛法放在下一课。",
    }
]
