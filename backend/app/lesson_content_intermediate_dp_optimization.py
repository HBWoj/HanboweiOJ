"""Intermediate lesson: state-compressed DP and common transition optimizations."""

INTERMEDIATE_DP_OPTIMIZATION_LESSONS = [
    {
        "id": "intermediate.algorithm.dp_optimization.lesson-01",
        "knowledge_point_id": "intermediate.algorithm.dp_optimization",
        "title": "动态规划优化：状态压缩与转移优化",
        "stage": "intermediate",
        "difficulty": 7,
        "duration_minutes": 180,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [23],
            "knowledge": "动态规划优化：学习状态压缩和常见转移优化。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握基础动态规划、背包、位运算和单调队列的提高级学习者",
        "prerequisites": [
            "理解状态、阶段、转移、初值和答案之间的关系。",
            "掌握 0/1 背包、线性 DP 和基本滚动数组优化。",
            "熟悉二进制位运算、vector、deque 和 long long。",
            "能分析 O(nW)、O(n^2 2^n) 等复杂度并估算内存。",
        ],
        "objectives": [
            "理解动态规划优化必须保持原状态定义和转移结果不变。",
            "能用整数二进制掩码表示一个集合，并实现成员判断、加入和删除操作。",
            "能设计状态压缩 DP，解决顶点数较小的集合状态问题。",
            "理解状态压缩 DP 的 O(n2^n) 或 O(n^2 2^n) 时间与 O(n2^n) 空间代价。",
            "能从有界背包转移式推导按余数分组的单调队列优化。",
            "能维护长度受限的滑动窗口最大值，并将有界背包转移从 O(Wc) 优化到 O(W)。",
            "能识别滚动数组、前缀和、单调队列等常见优化分别解决什么重复计算。",
            "能先验证优化前后状态等价，再根据数据范围判断优化是否必要。",
        ],
        "core_idea": "动态规划优化不是改变题目答案，而是减少状态存储或重复计算。状态压缩用二进制掩码表示小规模集合；转移优化则寻找代数变形或数据结构，把原本反复枚举的前驱状态快速求出。本课重点讲集合状态 DP 与单调队列优化有界背包，并回顾滚动数组和前缀和的适用条件。",
        "classroom_exercises": [
            "把集合 {1,3,4} 转成二进制掩码，练习判断某元素是否在集合中以及加入新元素后的掩码。",
            "在 4 个顶点的有向带权图上手工填写 dp[mask][last]，理解状态表示已访问集合和最后停留顶点。",
            "将有界背包按容量模 weight 分组，手工把转移式改写为滑动窗口最大值。",
        ],
        "previous_lesson_id": "intermediate.algorithm.manacher.lesson-01",
        "next_lesson": "线性代数基础：向量、矩阵及其基本运算。",
        "sections": [
            {
                "heading": "一、动态规划优化：先保正确，再减少计算",
                "paragraphs": [
                    "动态规划通常先定义状态，再写出状态转移。优化的目标是让相同的答案用更少的内存或更少的重复计算得到，而不是随意删掉状态或改变转移含义。",
                    "常见优化可以分成两类。空间优化减少同时保存的状态数量，例如滚动数组和一维背包；时间优化减少枚举前驱的成本，例如前缀和、单调队列、数据结构维护最优值等。",
                    "任何优化都必须回答三个问题：原来每个状态依赖哪些前置状态？这些依赖中是否存在重复计算？优化后的结构是否恰好维护了所有合法前驱，而没有遗漏或加入非法状态？",
                    "不要为了追求更复杂的算法而提前优化。先写出正确的朴素转移，分析瓶颈和数据范围，再选择能证明正确且复杂度足够的优化。",
                ],
            },
            {
                "heading": "二、状态压缩：用一个整数表示一个集合",
                "paragraphs": [
                    "当集合中的元素数量较少时，可以用一个整数的二进制位表示哪些元素已经被选中。若元素编号从 0 开始，第 i 位为 1 表示元素 i 在集合中，为 0 表示不在集合中。",
                    "判断元素 i 是否在集合中：mask & (1<<i) 是否非零。把元素 i 加入集合：mask | (1<<i)。把元素 i 从集合中删除：mask & ~(1<<i)。若只需要翻转该位，也可以使用 mask ^ (1<<i)，但要先明确原状态。",
                    "n 个元素共有 2^n 个子集，因此 mask 的取值范围是 0 到 (1<<n)-1。状态数量指数增长，状态压缩不是让大规模集合问题变成线性问题，而是让 n 较小的集合状态能够紧凑表示。",
                    "位移表达式 1<<n 使用 int 时，n 不能超过该整数类型可表示的位数。竞赛中常见 n≤20 的状态压缩可以使用 int；若 n 更大，应考虑 unsigned long long 或其他表示方式，同时重新估算 2^n 的内存和时间。",
                ],
            },
            {
                "heading": "三、状态压缩 DP：Hamilton 路径示例",
                "paragraphs": [
                    "给定 n 个顶点的完全有向带权图，从顶点 0 出发，要求每个顶点恰好访问一次，求路径总权值最小值。状态可以定义为 dp[mask][last]：已经访问的顶点集合是 mask，当前停在 last 时的最小路径代价。",
                    "初始状态为 dp[1<<0][0]=0，表示只访问了起点 0。若要从 last 转移到 next，必须保证 next 尚未在 mask 中；新状态是 mask|(1<<next)，代价增加 w[last][next]。",
                    "最终答案是所有 dp[(1<<n)-1][last] 的最小值。每个状态最多枚举 n 个 next，状态数约为 n*2^n，因此时间复杂度 O(n^2 2^n)，空间复杂度 O(n2^n)。",
                    "这个算法只适合 n 较小的情况。示例程序要求 1≤n≤18，并在读取 n 后检查范围；超出范围或输入失败时直接结束，避免非法下标、位移和不受控的内存分配。若 n 增大，不能只靠更快的电脑解决指数级增长问题，必须寻找不同的数学性质或算法。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <limits>
#include <vector>

int main() {
    int n;
    if (!(std::cin >> n) || n < 1 || n > 18) {
        return 0;
    }
    std::vector<std::vector<long long>> weight(
        n, std::vector<long long>(n, 0)
    );
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            std::cin >> weight[i][j];
        }
    }

    const long long INF = std::numeric_limits<long long>::max() / 4;
    int states = 1 << n;
    std::vector<std::vector<long long>> dp(
        states, std::vector<long long>(n, INF)
    );
    dp[1][0] = 0;

    for (int mask = 1; mask < states; ++mask) {
        if ((mask & 1) == 0) continue;
        for (int last = 0; last < n; ++last) {
            if ((mask & (1 << last)) == 0 || dp[mask][last] == INF) {
                continue;
            }
            for (int next = 0; next < n; ++next) {
                if (mask & (1 << next)) continue;
                int next_mask = mask | (1 << next);
                dp[next_mask][next] = std::min(
                    dp[next_mask][next],
                    dp[mask][last] + weight[last][next]
                );
            }
        }
    }

    long long answer = INF;
    for (int last = 0; last < n; ++last) {
        answer = std::min(answer, dp[states - 1][last]);
    }
    std::cout << answer << std::endl;
    return 0;
}""",
                "input": "4\n0 10 15 20\n5 0 9 10\n6 13 0 12\n8 8 9 0",
                "output": "29",
            },
            {
                "heading": "四、转移优化：从有界背包推导单调队列",
                "paragraphs": [
                    "有界背包有 n 种物品，第 i 种物品重量为 w、价值为 v、最多可选 c 件。示例程序要求 n≥0、capacity≥0、weight>0、count≥0，并在读取时检查这些条件，避免负容量分配、零重量取模除零和负数量破坏窗口定义。设 old[j] 是处理当前物品前，容量不超过 j 时的最大价值。朴素转移为 new[j]=max(old[j-k*w]+k*v)，其中 0≤k≤c 且 k*w≤j。",
                    "朴素方法对每个容量 j 枚举 k，单个物品最坏需要 O(Wc)。为了减少重复枚举，把容量按余数 r=j mod w 分组。同一组容量依次为 r、r+w、r+2w……，只在这一组内发生转移。",
                    "令 j=r+x*w，并把前驱容量写成 r+y*w。转移式变为 new[r+x*w]=x*v+max(old[r+y*w]-y*v)，其中 y 的范围是 [x-c,x]。这就是一个长度最多 c+1 的滑动窗口最大值。",
                    "使用单调递减队列维护 old[r+y*w]-y*v 的最大值。队首始终是窗口内最大值；每个 y 最多入队和出队一次，因此每个余数组线性处理，单个物品总计 O(W)，全部物品 O(nW)。",
                    "实现时必须用 old 保存处理当前物品前的状态。若直接从已经更新的 dp 中读取前驱，就可能在同一物品内重复使用，改变题目原本的有界数量限制。",
                ],
                "code": """#include <deque>
#include <iostream>
#include <vector>

int main() {
    int n, capacity;
    if (!(std::cin >> n >> capacity) || n < 0 || capacity < 0) {
        return 0;
    }
    std::vector<long long> dp(capacity + 1, 0);

    for (int item = 0; item < n; ++item) {
        int weight, count;
        long long value;
        if (!(std::cin >> weight >> value >> count) || weight <= 0 || count < 0) {
            return 0;
        }
        std::vector<long long> old = dp;

        for (int r = 0; r < weight && r <= capacity; ++r) {
            std::deque<int> q;
            int max_x = (capacity - r) / weight;
            for (int x = 0; x <= max_x; ++x) {
                while (!q.empty() && q.front() < x - count) {
                    q.pop_front();
                }

                long long current = old[r + x * weight] -
                                    static_cast<long long>(x) * value;
                while (!q.empty()) {
                    int back = q.back();
                    long long back_value = old[r + back * weight] -
                                           static_cast<long long>(back) * value;
                    if (back_value > current) break;
                    q.pop_back();
                }
                q.push_back(x);

                int best = q.front();
                dp[r + x * weight] =
                    old[r + best * weight] +
                    static_cast<long long>(x - best) * value;
            }
        }
    }

    std::cout << dp[capacity] << std::endl;
    return 0;
}""",
                "input": "2 7\n2 3 3\n3 4 2",
                "output": "10",
            },
            {
                "heading": "五、滚动数组与前缀和：减少存储和重复求和",
                "paragraphs": [
                    "若 dp[i] 只依赖上一层 dp[i-1]，可以只保存上一层和当前层；若只依赖少数几个前置状态，还可以用几个变量滚动保存。这就是滚动数组或滚动变量优化。",
                    "滚动优化要特别注意更新顺序。0/1 背包的一维容量必须从大到小更新，避免当前物品在同一轮被重复使用；完全背包通常从小到大更新，允许同一物品重复使用。更新方向来自状态依赖关系，不是可以随意选择的编码习惯。",
                    "若状态转移需要反复计算区间和，可以预先计算前缀和 prefix[i]，把区间 [l,r] 的和变成 prefix[r+1]-prefix[l]，将每次 O(n) 的重复求和降为 O(1)。",
                    "滚动数组、前缀和和单调队列解决的是不同瓶颈：滚动数组省空间，前缀和快速回答区间求和，单调队列维护滑动窗口最值。先识别重复计算的结构，再选择对应工具。",
                ],
            },
            {
                "heading": "六、优化的边界：复杂度、内存和数值范围",
                "paragraphs": [
                    "状态压缩 DP 的状态数量随 2^n 增长。n 从 18 增加到 25，状态数量会增加 128 倍左右；必须同时估算时间和内存，不能只看代码能否通过编译。",
                    "有界背包单调队列优化把每个物品的容量转移降为 O(W)，但仍然需要 O(nW) 总时间。若 n 和 W 都很大，仍可能不够，需要进一步利用题目性质或其他算法。",
                    "DP 数值可能是多个边权、价值或方案数累加的结果。根据约束选择 long long 或更大的整数类型；使用 INF 时，进行加法前要确认前驱状态可达并留出溢出余量。",
                    "优化不自动保证正确。状态压缩必须保证每一位含义一致；单调队列必须保证窗口边界正确；滚动数组必须保证旧状态没有被覆盖后再使用。",
                ],
            },
            {
                "heading": "七、如何判断该使用哪种优化",
                "paragraphs": [
                    "题目状态里出现“已选择哪些元素”“访问过哪些点”“某些任务是否完成”，且元素数量很小，可以考虑状态压缩 DP。若 n 达到几十或几百，2^n 通常不可行。",
                    "状态只依赖前一层或少数几层，可以考虑滚动数组；状态反复查询区间和，可以考虑前缀和；转移是固定长度滑动窗口内的最大值或最小值，可以考虑单调队列。",
                    "有界背包中，容量转移需要枚举每种物品的使用数量，且重量为正整数，可以按容量模 weight 分组并使用单调队列优化。",
                    "不要只因为题目出现 DP 就套用所有优化。必须先写出状态方程，再确认它满足相应优化的数学条件；不满足条件时，强行套模板会产生错误答案。",
                ],
            },
            {
                "heading": "八、实现检查与总结",
                "paragraphs": [
                    "状态压缩要统一元素编号、位移方向和集合含义；确认 1<<n 不会发生整数位宽问题，并估算 dp[2^n][n] 的内存。",
                    "单调队列优化有界背包要先复制 old，按余数分组，先移除窗口外下标，再维护队列单调性，最后用队首计算当前状态。窗口左边界是 x-count。",
                    "滚动数组要从依赖关系决定更新方向；前缀和要明确 prefix[i] 表示前 i 个元素之和，避免左右端点差 1。",
                    "最终原则：先定义正确状态和朴素转移，再证明优化后每个状态的候选集合完全相同，最后分析时间、空间和数值范围。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "认为状态压缩能让任意规模的集合问题都变快。",
                "why": "n 个元素有 2^n 个子集，状态数量仍然是指数级。",
                "fix": "先估算 n、2^n、n2^n 的时间和内存，确认规模适合后再使用。",
            },
            {
                "mistake": "忘记统一 bitmask 中元素的编号起点。",
                "why": "有的代码从 0 编号，有的题目从 1 编号，位移容易错一位。",
                "fix": "在状态定义中明确第 i 位对应哪个元素，并统一使用 0-based 下标。",
            },
            {
                "mistake": "状态压缩转移时允许把已经访问的元素再次加入。",
                "why": "这会破坏集合状态的含义，可能导致重复访问。",
                "fix": "转移前检查 mask & (1<<next) 是否为 0。",
            },
            {
                "mistake": "只估算状态数量，不估算 dp 数组内存。",
                "why": "dp[mask][last] 需要约 n2^n 个数值，long long 会占用更多空间。",
                "fix": "用字节数估算内存，并根据题目限制缩小 n 或更换状态设计。",
            },
            {
                "mistake": "有界背包优化时直接从已经更新的 dp 读取前驱。",
                "why": "当前物品可能在同一轮被重复使用，破坏数量上限。",
                "fix": "每种物品开始时保存 old=dp，所有转移只从 old 读取。",
            },
            {
                "mistake": "单调队列窗口左边界写错。",
                "why": "有界背包前驱下标必须满足 y≥x-count，少一位或多一位都会改变可选件数。",
                "fix": "队首下标小于 x-count 时移出，窗口保持 [x-count,x]。",
            },
            {
                "mistake": "单调队列维护原始 dp 值，而不是变形后的值。",
                "why": "转移式包含 x*v-y*v，窗口内需要比较 old[r+y*w]-y*v。",
                "fix": "先代数变形，再把 deque 维护的候选值写清楚。",
            },
            {
                "mistake": "滚动数组更新方向随意选择。",
                "why": "更新顺序决定当前物品是否可能被重复使用。",
                "fix": "从状态依赖关系推导遍历方向；0/1 背包倒序，完全背包正序。",
            },
            {
                "mistake": "使用 int 累加可能很大的价值或路径代价。",
                "why": "多项累加可能超过 int 范围。",
                "fix": "根据约束使用 long long，并安全选择 INF 哨兵值。",
            },
            {
                "mistake": "只因为复杂度变小就认为优化一定正确。",
                "why": "优化可能改变合法前驱集合、更新顺序或状态含义。",
                "fix": "逐项证明优化后的候选状态与原转移完全等价，再编写代码。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-dp-optimization-ex1",
                "level": "基础巩固",
                "prompt": "用二进制掩码表示集合 {0,2,3}，并判断元素 2 是否在集合中。",
                "input": "",
                "output": "掩码为二进制 1101（十进制 13）；元素 2 在集合中，因为 mask & (1<<2) 非零。",
                "hint": "第 i 位表示编号为 i 的元素是否被选中。",
            },
            {
                "id": "intermediate-dp-optimization-ex2",
                "level": "综合应用",
                "prompt": "有一种物品重量为 2、价值为 3、最多 3 件，背包容量为 5。最多能获得多少价值？",
                "input": "",
                "output": "6。最多选择 2 件，总重量 4，总价值 6。",
                "hint": "枚举合法件数 0、1、2；不能超过容量或数量上限。",
            },
            {
                "id": "intermediate-dp-optimization-ex3",
                "level": "迁移挑战",
                "prompt": "有界背包转移中，为什么把容量按 weight 的余数分组后，可以用长度为 count+1 的滑动窗口？",
                "input": "",
                "output": "同一余数类的容量依次相差 weight；前驱容量对应的组内下标 y 必须满足 x-count≤y≤x，因此恰好是一个长度至多 count+1 的滑动窗口。",
                "hint": "令 j=r+x*weight，把 j-k*weight 写成 r+(x-k)*weight。",
            },
        ],
        "summary": [
            "动态规划优化必须保持状态定义和合法转移不变，只减少空间或重复计算。",
            "状态压缩用二进制 mask 表示小规模集合，状态数为 2^n，适合 n 较小的问题。",
            "Hamilton 路径示例使用 dp[mask][last]，时间 O(n^2 2^n)，空间 O(n2^n)。",
            "有界背包可按容量对 weight 的余数分组，把转移改写为滑动窗口最大值。",
            "单调队列优化后每种物品 O(W)，总复杂度 O(nW)，必须从 old 状态转移。",
            "滚动数组省空间，前缀和快速求区间和；不同优化解决不同瓶颈。",
            "先证明优化后候选状态集合与原转移完全等价，再分析时间、空间和数值范围。",
        ],
        "mastery_check": [
            "我能用二进制位表示集合，并完成判断、加入和删除操作。",
            "我能解释状态压缩 DP 中 mask 和 last 的含义。",
            "我能估算 2^n 状态数量和 dp 数组的内存需求。",
            "我能写出小规模 Hamilton 路径的状态压缩 DP。",
            "我能从有界背包朴素转移推导余数分组公式。",
            "我能说明单调队列维护的候选值为什么是 old[r+y*w]-y*v。",
            "我能正确维护窗口 [x-count,x] 并使用 old 防止重复使用物品。",
            "我能区分滚动数组、前缀和、状态压缩和单调队列各自解决的问题。",
            "我能先证明优化正确，再分析时间复杂度、空间复杂度和整数范围。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课分两条主线：小规模集合状态的二进制压缩，以及有界背包的单调队列转移优化。学生必须先写出朴素状态方程，再完成代数变形和窗口推导。0/1 背包一维压缩已在基础背包课讲授，本课只回顾其更新方向，不重复展开。洛谷映射尚未逐题核验，保持空映射。",
    }
]
