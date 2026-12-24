"""Intermediate lesson: Manacher's algorithm for palindromic substrings."""

INTERMEDIATE_MANACHER_LESSONS = [
    {
        "id": "intermediate.algorithm.manacher.lesson-01",
        "knowledge_point_id": "intermediate.algorithm.manacher",
        "title": "Manacher 算法：线性时间求最长回文子串",
        "stage": "intermediate",
        "difficulty": 7,
        "duration_minutes": 150,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [22],
            "knowledge": "Manacher 算法：在线性时间内处理回文子串问题。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握字符串、数组、中心扩展和线性复杂度分析的提高级学习者",
        "prerequisites": [
            "能使用 std::string 和 vector 处理字符串及数组。",
            "理解回文串的定义，能从中心向两侧扩展判断回文。",
            "掌握闭区间 [l,r]、下标边界和奇偶分类。",
            "能解释 O(n^2) 与 O(n) 的时间复杂度差异。",
        ],
        "objectives": [
            "区分回文子串与回文子序列，理解 Manacher 解决的是连续子串问题。",
            "理解奇数长度回文与偶数长度回文具有不同的中心位置。",
            "能定义并计算奇回文半径 d1[i] 和偶回文半径 d2[i]。",
            "理解维护最右回文边界 [l,r] 如何复用已知回文的对称信息。",
            "能使用 Manacher 在线性时间内求最长回文子串。",
            "能使用半径数组统计回文子串出现次数，并使用 long long 保存计数。",
            "正确处理空串、单字符、全相同字符、偶数中心和多个最长答案。",
            "能解释算法时间复杂度 O(n) 与辅助空间复杂度 O(n)。",
        ],
        "core_idea": "Manacher 利用当前最右回文区间 [l,r] 的对称性，把新中心 i 映射到镜像位置，从已有半径中取得一个安全的初始值，再向外扩展。每个字符只会被常数次地纳入最右边界扩展，因此总时间复杂度为 O(n)。奇数中心与偶数中心分别用 d1 和 d2 处理，无需插入分隔符。",
        "classroom_exercises": [
            "在字符串 abba 上分别标出奇数中心和偶数中心，手工计算 d1 与 d2 数组。",
            "对字符串 abacaba 画出当前最右回文区间，找出新中心的镜像位置并说明初始半径来源。",
            "比较中心扩展和 Manacher 在字符串 aaaaaaaa 上的比较次数增长趋势。",
        ],
        "previous_lesson_id": "intermediate.algorithm.kmp.lesson-01",
        "next_lesson": "动态规划优化：状态压缩与常见转移优化。",
        "sections": [
            {
                "heading": "一、回文子串：连续字符中的对称结构",
                "paragraphs": [
                    "回文串从左向右读和从右向左读完全相同，例如 aba、abba 和 a。回文子串必须是原字符串中的连续一段；回文子序列则允许跳过字符，两者不是同一个问题。",
                    "最直接的方法是枚举每个可能的中心，再向左右扩展，直到越界或两侧字符不同。一个长度为 n 的字符串有 n 个字符中心和 n-1 个字符间隙中心，共 2n-1 个中心。",
                    "对每个中心单独扩展，最坏情况下每次扩展 O(n)，总时间 O(n^2)。例如字符串全部由字符 a 组成时，几乎每个中心都能扩展很远。",
                    "Manacher 的目标是在保留中心扩展直观性的同时，利用已经得到的回文区间信息，避免对相同字符区间重复比较，把总时间降到 O(n)。",
                ],
            },
            {
                "heading": "二、奇数中心与偶数中心：两套半径定义",
                "paragraphs": [
                    "奇数长度回文的中心是某个字符。例如 abacaba 的中心是中间的 c。定义 d1[i] 为以 i 为中心的最长奇回文半径，半径包含中心本身，因此对应回文区间为 [i-d1[i]+1, i+d1[i]-1]，长度为 2*d1[i]-1。",
                    "偶数长度回文的中心位于两个字符之间。例如 abba 的中心在两个 b 之间。定义 d2[i] 为以 i-1 与 i 之间的间隙为中心的最长偶回文半径，对应区间为 [i-d2[i], i+d2[i]-1]，长度为 2*d2[i]。",
                    "用两个数组分别处理奇偶中心，比插入特殊分隔符更容易解释边界，也避免特殊字符与原字符串字符冲突。d1 和 d2 的长度都为 n。",
                    "空字符串没有任何中心，d1 和 d2 都是空数组。单字符字符串的 d1 值为 1，d2 值为 0。",
                ],
            },
            {
                "heading": "三、维护最右回文区间：利用镜像信息",
                "paragraphs": [
                    "扫描中心 i 时，维护此前找到的最右回文区间 [l,r]，区间端点都包含在回文中。若 i>r，当前中心在区间外，只能从最小半径开始扩展；若 i≤r，就可以利用区间对称性找到镜像中心。",
                    "奇数中心的镜像位置是 l+r-i。若镜像中心已有半径 d1[mirror]，当前中心至少可以从 min(d1[mirror], r-i+1) 开始尝试。偶数中心的镜像位置是 l+r-i+1，初始半径为 min(d2[mirror], r-i+1)。",
                    "为什么要取最小值？镜像回文可能延伸到当前最右边界之外，但 [l,r] 外的字符还没有得到对称性保证。只能安全复用边界以内的部分，越过 r 的部分必须继续比较。",
                    "扩展结束后，如果当前回文的右端点超过 r，就更新 [l,r]。区间右端点只会向右移动，正是这一性质保证了总扩展次数为线性级别。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string s;
    std::getline(std::cin, s);
    int n = static_cast<int>(s.size());
    std::vector<int> d1(n, 0), d2(n, 0);

    int l = 0, r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 1 : std::min(d1[l + r - i], r - i + 1);
        while (i - k >= 0 && i + k < n && s[i - k] == s[i + k]) {
            ++k;
        }
        d1[i] = k;
        if (i + k - 1 > r) {
            l = i - k + 1;
            r = i + k - 1;
        }
    }

    l = 0;
    r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 0 : std::min(d2[l + r - i + 1], r - i + 1);
        while (i - k - 1 >= 0 && i + k < n &&
               s[i - k - 1] == s[i + k]) {
            ++k;
        }
        d2[i] = k;
        if (i + k - 1 > r) {
            l = i - k;
            r = i + k - 1;
        }
    }

    for (int i = 0; i < n; ++i) {
        if (i > 0) std::cout << ' ';
        std::cout << d1[i];
    }
    std::cout << std::endl;
    for (int i = 0; i < n; ++i) {
        if (i > 0) std::cout << ' ';
        std::cout << d2[i];
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "abba",
                "output": "1 1 1 1\n0 0 2 0",
            },
            {
                "heading": "四、用半径数组求最长回文子串",
                "paragraphs": [
                    "求出 d1 和 d2 后，最长回文子串只需枚举所有中心。奇回文长度为 2*d1[i]-1，起点为 i-d1[i]+1；偶回文长度为 2*d2[i]，起点为 i-d2[i]。",
                    "比较长度即可找到最长答案。如果题目要求多个最长答案中的最左位置，应在长度相同时继续比较起点；不能只依赖某一种中心的扫描顺序。",
                    "下面的程序在长度相同时选择起点最小的答案，并输出最长长度和对应子串。若字符串为空，则输出长度 0 和空串。",
                    "半径数组记录的是每个中心能扩展的最大范围，不是回文子串的起止下标；使用时要按奇偶公式转换。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string s;
    std::getline(std::cin, s);
    int n = static_cast<int>(s.size());
    std::vector<int> d1(n, 0), d2(n, 0);

    int l = 0, r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 1 : std::min(d1[l + r - i], r - i + 1);
        while (i - k >= 0 && i + k < n && s[i - k] == s[i + k]) ++k;
        d1[i] = k;
        if (i + k - 1 > r) {
            l = i - k + 1;
            r = i + k - 1;
        }
    }

    l = 0;
    r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 0 : std::min(d2[l + r - i + 1], r - i + 1);
        while (i - k - 1 >= 0 && i + k < n &&
               s[i - k - 1] == s[i + k]) ++k;
        d2[i] = k;
        if (i + k - 1 > r) {
            l = i - k;
            r = i + k - 1;
        }
    }

    int best_length = 0;
    int best_start = 0;
    for (int i = 0; i < n; ++i) {
        int odd_length = 2 * d1[i] - 1;
        int odd_start = i - d1[i] + 1;
        if (odd_length > best_length ||
            (odd_length == best_length && odd_start < best_start)) {
            best_length = odd_length;
            best_start = odd_start;
        }

        int even_length = 2 * d2[i];
        int even_start = i - d2[i];
        if (even_length > best_length ||
            (even_length == best_length && even_start < best_start)) {
            best_length = even_length;
            best_start = even_start;
        }
    }

    std::cout << best_length << std::endl;
    std::cout << s.substr(best_start, best_length) << std::endl;
    return 0;
}""",
                "input": "babad",
                "output": "3\nbab",
            },
            {
                "heading": "五、统计回文子串总数",
                "paragraphs": [
                    "每个奇数中心 i 贡献 d1[i] 个回文子串：半径 1、2、一直到 d1[i]。每个偶数中心 i 同样贡献 d2[i] 个回文子串。",
                    "因此，所有回文子串出现次数（按起点和终点区分，相同内容出现在不同位置要分别计数）等于所有 d1[i] 与 d2[i] 的总和。",
                    "总数可能达到 n(n+1)/2，超过 int 的范围，因此使用 long long 累加。注意这里统计的是出现次数，不是不同内容的回文字符串种类数；不同种类的去重统计需要其他数据结构或方法。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string s;
    std::getline(std::cin, s);
    int n = static_cast<int>(s.size());
    std::vector<int> d1(n, 0), d2(n, 0);

    int l = 0, r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 1 : std::min(d1[l + r - i], r - i + 1);
        while (i - k >= 0 && i + k < n && s[i - k] == s[i + k]) ++k;
        d1[i] = k;
        if (i + k - 1 > r) {
            l = i - k + 1;
            r = i + k - 1;
        }
    }

    l = 0;
    r = -1;
    for (int i = 0; i < n; ++i) {
        int k = (i > r) ? 0 : std::min(d2[l + r - i + 1], r - i + 1);
        while (i - k - 1 >= 0 && i + k < n &&
               s[i - k - 1] == s[i + k]) ++k;
        d2[i] = k;
        if (i + k - 1 > r) {
            l = i - k;
            r = i + k - 1;
        }
    }

    long long total = 0;
    for (int i = 0; i < n; ++i) {
        total += d1[i] + d2[i];
    }
    std::cout << total << std::endl;
    return 0;
}""",
                "input": "aaa",
                "output": "6",
            },
            {
                "heading": "六、Manacher 与朴素中心扩展的区别",
                "paragraphs": [
                    "朴素中心扩展每个中心都从半径 1 或 0 开始，可能重复比较大量已经检查过的字符。Manacher 维护最右回文区间，让新中心从镜像中心的已知半径开始。",
                    "Manacher 并不是把所有中心都变成常数时间，而是保证越过当前最右边界的扩展总次数为 O(n)。每当右边界增加，才产生新的字符比较；右边界不会向左移动。",
                    "若只求最长回文子串，中心扩展在小数据上可能更容易实现；若 n 较大且需要线性时间保证，Manacher 更合适。",
                    "Manacher 求的是回文子串，不是回文子序列。回文子序列允许删除字符而保持相对顺序，通常需要动态规划等其他方法。",
                ],
            },
            {
                "heading": "七、边界与调试：先核对半径，再核对答案",
                "paragraphs": [
                    "奇回文 d1[i] 至少为 1，偶回文 d2[i] 可以为 0。两套循环中的镜像位置公式不同，不能把 d1 的 l+r-i 直接复制给 d2。",
                    "维护的 [l,r] 是闭区间。若 i>r，奇回文初始半径为 1，偶回文初始半径为 0；若 i≤r，才从镜像半径与 r-i+1 的较小值开始。",
                    "更新区间时，奇回文左端点是 i-k+1，偶回文左端点是 i-k；两者右端点都是 i+k-1。把这两个左端点公式写混，是常见的 off-by-one 错误。",
                    "调试时先用单字符、两个相同字符、两个不同字符、abba、aaaaa 和 abacaba 等短串。分别检查 d1、d2，再检查最长子串和总数。",
                ],
            },
            {
                "heading": "八、实现检查与复杂度总结",
                "paragraphs": [
                    "两遍 Manacher 都是 O(n) 时间，d1 和 d2 各占 O(n) 空间。最长回文子串扫描半径数组 O(n)，统计回文子串总数也是 O(n)。",
                    "统计数量使用 long long；半径和起点下标使用 int 通常足够，但仍应按题目 n 的约束选择类型。",
                    "空串时所有数组为空，最长长度和回文子串数量都是 0。单字符时最长长度为 1、回文子串数量为 1。",
                    "最终核对三件事：奇偶中心分开处理；镜像初始半径不越过最右边界；每次扩展后只在右端点变大时更新 [l,r]。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "只枚举字符中心，遗漏偶数长度回文。",
                "why": "abba 的中心在两个字符之间，不位于某个字符上。",
                "fix": "分别计算奇回文 d1 和偶回文 d2，或使用经过严格定义的变换串方法。",
            },
            {
                "mistake": "把 d1[i] 当作回文长度。",
                "why": "d1 是包含中心的半径，奇回文长度为 2*d1[i]-1。",
                "fix": "使用奇回文区间 [i-d1[i]+1, i+d1[i]-1] 和长度公式。",
            },
            {
                "mistake": "把 d2[i] 的中心理解为字符 i。",
                "why": "d2[i] 的中心在 i-1 与 i 之间。",
                "fix": "使用偶回文区间 [i-d2[i], i+d2[i]-1]，长度为 2*d2[i]。",
            },
            {
                "mistake": "偶回文镜像位置也使用 l+r-i。",
                "why": "偶回文中心在字符间隙，镜像公式比奇回文多 1。",
                "fix": "奇中心使用 l+r-i；偶中心使用 l+r-i+1。",
            },
            {
                "mistake": "复用镜像半径时不限制到 r-i+1。",
                "why": "当前最右回文区间之外的字符尚未获得对称性保证。",
                "fix": "初始半径取镜像半径与 r-i+1 的较小值，再向外实际比较。",
            },
            {
                "mistake": "把维护区间 [l,r] 当成右端点开区间。",
                "why": "算法中的 r 是已包含在回文内的最右下标。",
                "fix": "统一使用闭区间，右侧剩余可复用长度为 r-i+1。",
            },
            {
                "mistake": "偶回文更新左端点时写成 i-k+1。",
                "why": "偶回文左右两侧都不包含单独的中心字符，左端点应为 i-k。",
                "fix": "奇回文左端点 i-k+1，偶回文左端点 i-k。",
            },
            {
                "mistake": "统计回文子串数量时只统计最长回文。",
                "why": "每个中心的所有半径都对应一个回文子串出现。",
                "fix": "总数为 sum(d1[i]+d2[i])，相同内容的不同位置分别计数。",
            },
            {
                "mistake": "用 int 保存所有回文子串的总数。",
                "why": "全相同字符串有 n(n+1)/2 个回文子串，数量可能超过 int。",
                "fix": "用 long long 累加半径数组之和。",
            },
            {
                "mistake": "把回文子串与回文子序列混为一谈。",
                "why": "子串必须连续，子序列可以跳过字符。",
                "fix": "先检查题目是否要求连续区间；Manacher 只解决回文子串。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-manacher-ex1",
                "level": "基础巩固",
                "prompt": "字符串 abba 的最长回文子串是什么？它属于奇数长度还是偶数长度回文？",
                "input": "",
                "output": "abba，长度为 4，是偶数长度回文，中心位于两个 b 之间。",
                "hint": "观察中心不是某个字符，而是两个字符之间的间隙。",
            },
            {
                "id": "intermediate-manacher-ex2",
                "level": "综合应用",
                "prompt": "字符串 aaa 一共有多少个回文子串出现？",
                "input": "",
                "output": "6 个：a（位置 1）、a（位置 2）、a（位置 3）、aa（位置 1-2）、aa（位置 2-3）、aaa。",
                "hint": "每个奇数中心和偶数中心分别贡献对应半径个数。",
            },
            {
                "id": "intermediate-manacher-ex3",
                "level": "迁移挑战",
                "prompt": "为什么 Manacher 不能直接用来求最长回文子序列？",
                "input": "",
                "output": "Manacher 只检查连续区间的回文；回文子序列允许跳过字符，状态关系不同，通常需要动态规划等方法。",
                "hint": "比较 abca 的回文子串和回文子序列。",
            },
        ],
        "summary": [
            "Manacher 通过复用最右回文区间的镜像信息，把中心扩展优化到 O(n)。",
            "d1[i] 是以字符 i 为中心的奇回文半径，长度为 2*d1[i]-1。",
            "d2[i] 是以 i-1 与 i 间隙为中心的偶回文半径，长度为 2*d2[i]。",
            "奇中心镜像位置为 l+r-i，偶中心镜像位置为 l+r-i+1。",
            "复用镜像半径时必须限制在 r-i+1 以内，再向外比较。",
            "最长回文子串可由半径数组 O(n) 求出；回文子串出现总数为 sum(d1[i]+d2[i])。",
        ],
        "mastery_check": [
            "我能区分回文子串和回文子序列。",
            "我能说明奇数长度与偶数长度回文中心的不同。",
            "我能解释 d1[i] 与 d2[i] 的定义和区间换算公式。",
            "我能手工计算短字符串的奇回文和偶回文半径。",
            "我能解释 Manacher 为什么维护最右回文区间 [l,r]。",
            "我能写出奇中心和偶中心各自正确的镜像位置公式。",
            "我能使用 Manacher 求最长回文子串并处理多个最长答案。",
            "我能使用半径数组统计回文子串出现次数，并使用 long long。",
            "我能解释算法 O(n) 时间复杂度的原因。",
        ],
        "luogu_problems": [],
        "teacher_note": "建议用 abba 先讲清偶数中心，再用 abacaba 讲镜像复用。不要只让学生背 d1/d2 代码；应让学生画出闭区间 [l,r]、镜像中心和 r-i+1 的限制。洛谷映射尚未逐题核验，保持空映射。",
    }
]
