"""Beginner lesson: prefix sums for fast range queries."""

PREFIX_SUM_LESSONS = [
    {
        "id": "beginner.algorithm.prefix_sum.lesson-01",
        "knowledge_point_id": "beginner.algorithm.prefix_sum",
        "title": "前缀和：快速计算区间总和",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [14],
            "knowledge": "算法基础：使用前缀累计信息快速回答区间求和问题。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用一维数组保存一组数据。",
            "理解循环累计求和的过程。",
            "能理解数组下标从 0 开始的常见写法。",
        ],
        "objectives": [
            "理解前缀和表示从起点到某个位置的累计和。",
            "能用长度为 n+1 的数组构造一维前缀和。",
            "能使用两个前缀和之差计算任意连续区间的和。",
            "理解预处理 O(n)、单次区间查询 O(1) 的时间复杂度。",
            "能正确处理空数组、单元素区间和左右边界。",
        ],
        "core_idea": "先计算每个位置之前所有元素的累计和，再用两个前缀和相减，就能快速得到一段连续区间的总和；适合数组不变、区间查询较多的场景。",
        "classroom_exercises": [
            "数组为 [2,4,1,3,5]，写出长度为 n+1 的前缀和数组。",
            "使用前缀和计算下标 1 到 3 的区间和，并与直接相加的结果核对。",
        ],
        "next_lesson": "差分：用相邻位置的变化量表示数组，快速处理区间整体加减。",
        "sections": [
            {
                "heading": "一、为什么需要前缀和",
                "paragraphs": [
                    "如果题目多次询问数组某一段连续元素的总和，每次都从左端点加到右端点，可能会重复计算很多元素。",
                    "例如，同一个数组有很多次区间求和请求，若每次都重新遍历区间，最坏情况下每次查询都可能需要 O(n) 时间。",
                    "前缀和的思路是提前计算从数组开头到每个位置的累计结果。之后查询区间时，只需要做一次减法，就能得到区间和。",
                ],
                "code": "",
            },
            {
                "heading": "二、构造前缀和数组",
                "paragraphs": [
                    "设原数组为 a，定义 prefix[i] 表示原数组下标 0 到 i-1 的元素之和。这样 prefix[0] = 0，prefix[1] = a[0]，prefix[2] = a[0] + a[1]。",
                    "递推关系是 prefix[i+1] = prefix[i] + a[i]。从左到右遍历一次，就能构造全部前缀和。",
                    "前缀和数组长度需要是 n+1，因为它保存了空前缀和 n 个位置之后的累计结果。多出来的第 0 项能让区间公式更整齐。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int n;\n    long long a[100005], prefix[100006];\n    std::cin >> n;\n    prefix[0] = 0;\n    for (int i = 0; i < n; ++i) {\n        std::cin >> a[i];\n        prefix[i + 1] = prefix[i] + a[i];\n    }\n    for (int i = 0; i <= n; ++i) {\n        std::cout << prefix[i] << (i == n ? '\\n' : ' ');\n    }\n    return 0;\n}",
                "input": "5\n2 4 1 3 5",
                "output": "0 2 6 7 10 15",
            },
            {
                "heading": "三、用两个前缀和计算区间和",
                "paragraphs": [
                    "如果要计算原数组下标 l 到 r 的区间和（两个端点都包含），答案就是 prefix[r+1] - prefix[l]。",
                    "为什么要减 prefix[l]？prefix[r+1] 包含了从 a[0] 到 a[r] 的全部元素；减去 prefix[l] 后，前面 a[0] 到 a[l-1] 的部分被抵消，剩下的正好是 a[l] 到 a[r]。",
                    "例如，数组 [2,4,1,3,5] 的 prefix 为 [0,2,6,7,10,15]。下标 1 到 3 的区间和是 prefix[4] - prefix[1] = 10 - 2 = 8。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int n, q;\n    long long prefix[100006];\n    std::cin >> n >> q;\n    prefix[0] = 0;\n    for (int i = 0; i < n; ++i) {\n        long long x;\n        std::cin >> x;\n        prefix[i + 1] = prefix[i] + x;\n    }\n    while (q--) {\n        int l, r;\n        std::cin >> l >> r;\n        std::cout << prefix[r + 1] - prefix[l] << '\\n';\n    }\n    return 0;\n}",
                "input": "5 2\n2 4 1 3 5\n1 3\n0 4",
                "output": "8\n15",
            },
            {
                "heading": "四、复杂度与适用场景",
                "paragraphs": [
                    "构造前缀和需要从左到右遍历 n 个元素，时间复杂度是 O(n)。构造完成后，每次区间求和只需要一次减法，时间复杂度是 O(1)。",
                    "如果有 q 次查询，直接逐段求和的工作量可能达到 O(nq)；前缀和的总工作量通常是 O(n+q)。当查询次数很多时，节省会很明显。",
                    "普通前缀和适合数组在查询期间不发生修改的情况。如果数组元素经常变化，原来的前缀和可能失效，需要学习差分、树状数组或线段树等其他方法。",
                ],
                "code": "",
            },
            {
                "heading": "五、边界和数据范围",
                "paragraphs": [
                    "本课使用从 0 开始的数组下标，区间 [l,r] 两端都包含，因此公式是 prefix[r+1] - prefix[l]。如果换成其他下标约定，公式也要相应调整。",
                    "单个元素区间 l == r 的结果应为 a[l]；整个数组区间 [0,n-1] 的结果应为 prefix[n]；空数组没有合法的非空查询区间。",
                    "累计和可能比单个元素大得多。若元素数量和数值范围较大，应使用 long long 保存前缀和，并根据题目约束确认不会超出范围。",
                ],
                "code": "",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把前缀和数组开成长度 n，导致 prefix[n] 越界。",
                "why": "前缀和需要保存 prefix[0] 到 prefix[n] 共 n+1 个值。",
                "fix": "开辟至少 n+1 个位置，并在构造前设置 prefix[0] = 0。",
            },
            {
                "mistake": "区间公式写成 prefix[r] - prefix[l]。",
                "why": "本课定义 prefix[i] 表示前 i 个元素之和，因此包含 a[r] 时要使用 prefix[r+1]。",
                "fix": "记住闭区间 [l,r] 的公式是 prefix[r+1] - prefix[l]。",
            },
            {
                "mistake": "忘记设置 prefix[0] = 0。",
                "why": "没有空前缀作为起点，后续递推和从下标 0 开始的查询会出错。",
                "fix": "构造前先初始化 prefix[0]，再依次计算 prefix[i+1]。",
            },
            {
                "mistake": "使用 int 保存可能很大的累计和。",
                "why": "许多元素相加后，结果可能超过单个元素的范围。",
                "fix": "根据元素数量和取值范围估算总和，必要时使用 long long。",
            },
            {
                "mistake": "数组发生修改后仍然使用旧前缀和回答查询。",
                "why": "原数组改变后，受影响位置之后的累计和也可能改变。",
                "fix": "确认题目是静态数组查询；若有频繁修改，应考虑其他数据结构。",
            },
        ],
        "exercises": [
            {
                "id": "prefix-sum-ex1",
                "level": "基础",
                "prompt": "数组为 [3,1,4,2]，按 prefix[0]=0、prefix[i+1]=prefix[i]+a[i] 定义，写出完整前缀和数组。",
                "input": "",
                "output": "0 3 4 8 10",
                "hint": "从左到右累加，每次把新结果放在下一个位置。",
            },
            {
                "id": "prefix-sum-ex2",
                "level": "基础",
                "prompt": "数组 [2,4,1,3,5] 的前缀和为 [0,2,6,7,10,15]，求原数组下标 1 到 3 的区间和。",
                "input": "",
                "output": "8",
                "hint": "使用 prefix[3+1] - prefix[1]。",
            },
            {
                "id": "prefix-sum-ex3",
                "level": "提高一点",
                "prompt": "输入 n、q 和 n 个整数，随后输入 q 个闭区间 [l,r]，输出每个区间的和。约束：1 <= n <= 100000，0 <= q <= 100000，0 <= l <= r < n。",
                "input": "5 2\n2 4 1 3 5\n1 3\n0 4",
                "output": "8\n15",
                "hint": "先构造 prefix，再用 prefix[r+1] - prefix[l] 回答每次查询。",
            },
        ],
        "summary": [
            "prefix[i] 表示原数组前 i 个元素的和，prefix[0] = 0。",
            "构造公式为 prefix[i+1] = prefix[i] + a[i]。",
            "闭区间 [l,r] 的区间和为 prefix[r+1] - prefix[l]。",
            "构造前缀和 O(n)，每次区间查询 O(1)。",
            "普通前缀和适合查询期间不修改的静态数组。",
            "累计和可能较大，应根据数据范围选择 long long。",
        ],
        "mastery_check": [
            "我能解释 prefix[i] 的含义。",
            "我能写出 prefix[0] 和递推公式。",
            "我知道前缀和数组需要 n+1 个位置。",
            "我能用两个前缀和计算闭区间 [l,r] 的和。",
            "我能解释前缀和构造和查询的时间复杂度。",
            "我知道数组修改后旧前缀和可能失效。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课统一采用 0-based 原数组和 prefix[i] 表示前 i 个元素之和的定义。题目尚未逐题核验前不绑定洛谷题号；涉及动态修改的区间查询留待树状数组或线段树课程。",
    }
]
