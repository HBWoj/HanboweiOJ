"""Beginner lesson on one-dimensional dynamic programming."""

DP_ONE_DIMENSIONAL_LESSONS = [
    {
        "id": "beginner.algorithm.dp_one_dimensional.lesson-01",
        "knowledge_point_id": "beginner.algorithm.dp_one_dimensional",
        "title": "一维动态规划：用数组保存逐步得到的答案",
        "stage": "beginner",
        "difficulty": 4,
        "duration_minutes": 65,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [15],
            "knowledge": "建立一维状态并按顺序计算。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解动态规划中的状态、转移和边界。",
            "会使用一维数组和循环。",
            "能从简单问题推导递推关系。",
        ],
        "objectives": [
            "理解一维 DP 使用一个下标表示子问题规模或位置。",
            "能根据题意定义 dp[i] 的含义。",
            "能推导简单的一维状态转移关系。",
            "能正确设置初始状态和边界。",
            "能按照依赖关系从小到大计算状态。",
            "能使用滚动变量优化只依赖少数前置状态的空间。",
            "能检查状态范围、转移顺序和答案溢出风险。",
        ],
        "core_idea": "一维动态规划用 dp[i] 保存与一个位置或规模 i 对应的子问题答案。通过明确的转移关系和计算顺序，逐步得到最终答案。",
        "classroom_exercises": [
            "用 dp[i] 表示爬到第 i 阶的方法数，填写 i 从 1 到 6 的状态表。",
            "用 dp[i] 表示前 i 个元素中能取得的最大和，讨论相邻元素不能同时选择时的转移。",
        ],
        "next_lesson": "基础背包问题：学习用状态表示容量限制下的最优选择。",
        "sections": [
            {
                "heading": "一、一维 DP 的状态表示",
                "paragraphs": [
                    "一维动态规划通常使用一个数组 dp 保存答案。下标 i 可以表示处理到第 i 个位置、考虑前 i 个物品，或规模为 i 的子问题。",
                    "例如爬楼梯问题中，dp[i] 表示恰好到达第 i 阶的方法数。这个定义决定了 dp[i] 应该如何从更小的状态得到。",
                    "不同题目即使都使用 dp[i]，含义也可能完全不同。不能只记数组形式，要结合题意解释每个状态。",
                ],
            },
            {
                "heading": "二、从递推关系得到状态转移",
                "paragraphs": [
                    "在每次可以爬 1 阶或 2 阶的楼梯问题中，到达第 i 阶的最后一步只有两种情况：从 i-1 阶爬 1 阶，或从 i-2 阶爬 2 阶。",
                    "因此 dp[i] = dp[i-1] + dp[i-2]。先明确 dp[1] 和 dp[2]，再从 i=3 开始逐步计算。",
                    "状态转移要确保情况完整且互不重复。可以从最后一步、最后一个选择或当前位置的决策来分析。",
                ],
            },
            {
                "heading": "三、按依赖顺序计算",
                "paragraphs": [
                    "若 dp[i] 依赖 dp[i-1] 和 dp[i-2]，就必须先算出较小下标的状态。因此通常从小到大遍历 i。",
                    "下面程序把每个状态保存到数组中，便于观察和打印。数组容量要覆盖题目允许的最大 n。",
                    "当题目要求 n=0 时，需要按题意定义 dp[0]；不能直接访问未设置的 dp[1]。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    const int MAXN = 100;\n    int n;\n    std::cin >> n; // 假设 1 <= n <= MAXN\n    int dp[MAXN + 1] = {};\n    dp[1] = 1;\n    if (n >= 2) dp[2] = 2;\n\n    for (int i = 3; i <= n; ++i) {\n        dp[i] = dp[i - 1] + dp[i - 2];\n    }\n    std::cout << dp[n] << '\\n';\n    return 0;\n}",
                "input": "6",
                "output": "13",
            },
            {
                "heading": "四、滚动变量优化空间",
                "paragraphs": [
                    "如果当前状态只依赖前两个状态，而不需要保留完整 dp 数组，可以使用两个变量保存最近的答案。",
                    "每计算出一个新状态，就把较早的状态向前移动，再把新答案保存为最新状态。这种做法称为空间优化或滚动变量。",
                    "空间优化后更省内存，但也更难回看之前的每个状态。如果题目需要恢复方案或输出完整状态表，就不能随意丢弃历史信息。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n; // 假设 n >= 1\n    long long previous = 1;\n    long long current = 1;\n\n    if (n == 1) {\n        std::cout << previous << '\\n';\n        return 0;\n    }\n    for (int i = 2; i <= n; ++i) {\n        long long nextValue = previous + current;\n        previous = current;\n        current = nextValue;\n    }\n    std::cout << current << '\\n';\n    return 0;\n}",
                "input": "5",
                "output": "8",
            },
            {
                "heading": "五、检查一维 DP 的常见边界",
                "paragraphs": [
                    "检查最小 n 时状态是否已经定义，检查循环从哪个下标开始，检查转移中访问的下标是否会小于 0 或超过数组范围。",
                    "如果状态保存的是方案数，数值可能增长很快。根据题目范围选择 long long，或按题目要求取模。",
                    "如果要恢复最优方案，需要额外记录选择信息或保留足够状态。只保存最优值不一定能还原具体方案。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "dp[i] 的含义没有定义清楚。",
                "why": "状态含义决定转移，定义不清会导致公式与题意不匹配。",
                "fix": "先用一句话准确说明 dp[i] 表示什么。",
            },
            {
                "mistake": "状态转移漏掉一种合法选择。",
                "why": "最终答案只统计了部分方案或可能性。",
                "fix": "从最后一步逐种分析，并确认所有情况都被覆盖。",
            },
            {
                "mistake": "状态转移重复计算同一种方案。",
                "why": "不同来源的情况没有正确划分。",
                "fix": "检查不同转移来源是否互不重叠。",
            },
            {
                "mistake": "边界状态设置错误。",
                "why": "后续状态都依赖边界答案，错误会不断传递。",
                "fix": "用最小规模输入直接根据题意确定初始值。",
            },
            {
                "mistake": "循环方向或起始下标错误。",
                "why": "当前状态可能依赖尚未计算的状态，或访问无效下标。",
                "fix": "根据转移关系画出依赖顺序，再确定循环范围。",
            },
            {
                "mistake": "空间优化时变量更新顺序错误。",
                "why": "先覆盖旧状态可能导致下一步失去所需的数据。",
                "fix": "先计算 nextValue，再按顺序移动 previous 和 current。",
            },
            {
                "mistake": "忽略答案可能溢出。",
                "why": "递推结果可能远大于输入值。",
                "fix": "估算最大状态值，选择合适类型或按题意取模。",
            },
        ],
        "exercises": [
            {
                "id": "dp-1d-ex1",
                "level": "基础",
                "prompt": "爬楼梯每次爬 1 阶或 2 阶，dp[1]=1、dp[2]=2、dp[i]=dp[i-1]+dp[i-2]。求 dp[4]。",
                "input": "",
                "output": "5",
                "hint": "先求 dp[3]=3，再求 dp[4]=5。",
            },
            {
                "id": "dp-1d-ex2",
                "level": "基础",
                "prompt": "如果 dp[i] 只依赖 dp[i-1] 和 dp[i-2]，能否只使用两个滚动变量保存计算所需的前置状态？",
                "input": "",
                "output": "可以",
                "hint": "每次计算后把旧状态向前移动。",
            },
            {
                "id": "dp-1d-ex3",
                "level": "提高一点",
                "prompt": "根据 dp[1]=1、dp[2]=1、dp[i]=dp[i-1]+dp[i-2]，求 dp[6]。",
                "input": "",
                "output": "8",
                "hint": "依次计算 1、1、2、3、5、8。",
            },
        ],
        "summary": [
            "一维 DP 用 dp[i] 表示一个位置或规模对应的子问题答案。",
            "先定义状态含义，再推导状态转移。",
            "初始状态必须与题意一致。",
            "计算顺序要保证依赖的状态已经得到。",
            "只依赖少数前置状态时，可以使用滚动变量优化空间。",
            "空间优化可能丢失历史状态，若需恢复方案要额外记录。",
            "检查下标、数据范围和答案溢出。",
        ],
        "mastery_check": [
            "我能准确解释一维 dp[i] 的含义。",
            "我能根据最后一步推导状态转移。",
            "我能确定初始状态和边界。",
            "我能按依赖顺序从小到大计算状态。",
            "我能手动填写一维 DP 状态表。",
            "我知道什么时候可以使用滚动变量优化空间。",
            "我会检查状态下标和答案范围。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课继续使用简单线性递推练习一维状态设计，并展示滚动变量优化。背包、区间 DP 和状态压缩等内容不在本课展开；洛谷题号待核验。",
    }
]
