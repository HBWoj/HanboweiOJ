"""Intermediate lesson: KMP string matching and the prefix function."""

INTERMEDIATE_KMP_LESSONS = [
    {
        "id": "intermediate.algorithm.kmp.lesson-01",
        "knowledge_point_id": "intermediate.algorithm.kmp",
        "title": "KMP 字符串匹配：前缀函数与失配回退",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 150,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [22],
            "knowledge": "KMP 字符串匹配：利用前缀信息加速模式串匹配。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握 C++ string、数组下标、循环和基本复杂度分析的提高级学习者",
        "prerequisites": [
            "能使用 std::string 保存和访问字符串字符。",
            "理解数组下标从 0 开始，能处理长度为 n 的字符串下标范围 [0,n-1]。",
            "掌握循环、函数和 vector 的基本使用。",
            "理解朴素匹配的逐位比较过程及 O(nm) 时间复杂度。",
        ],
        "objectives": [
            "准确区分文本串 text、模式串 pattern、前缀和后缀。",
            "理解 border 是一个字符串的相同真前缀与真后缀。",
            "能计算前缀函数 pi[i]，并解释它表示的最长真前缀长度。",
            "理解 KMP 在失配时为什么可以利用 pi 信息回退，而不必把文本指针移回起点。",
            "能实现 O(m) 前缀函数和 O(n+m) 的 KMP 匹配。",
            "正确处理完全匹配后的回退，从而找到重叠出现的位置。",
            "能使用 0-based 内部下标并按题目要求转换为 1-based 输出位置。",
            "能分析 KMP 的时间复杂度 O(n+m) 与辅助空间复杂度 O(m)。",
        ],
        "core_idea": "KMP 利用模式串自身的前缀与后缀信息，避免失配后从头比较。前缀函数 pi[i] 表示子串 pattern[0..i] 的最长相等真前缀和真后缀的长度。匹配到 j 个字符后若失配，就把 j 回退到 pi[j-1]，保留仍可能匹配的后缀信息，使总时间复杂度达到 O(n+m)。",
        "classroom_exercises": [
            "手工计算字符串 ababa 的前缀函数，说明每个位置最长相等真前后缀的长度。",
            "在文本 ababa 中查找模式串 aba，观察为什么匹配一次后不能把 j 简单清零，否则会漏掉重叠匹配。",
            "构造一个发生多次失配的模式串，逐步记录 j 如何通过 pi[j-1] 回退。",
        ],
        "previous_lesson_id": "intermediate.graph.mst.lesson-01",
        "next_lesson": "Manacher 算法：利用回文中心与对称性在线性时间处理回文子串。",
        "sections": [
            {
                "heading": "一、字符串匹配：在文本中寻找模式",
                "paragraphs": [
                    "给定文本串 text 和模式串 pattern，字符串匹配要找出 pattern 在 text 中出现的位置。文本长度记为 n，模式串长度记为 m。若要求输出所有出现位置，必须考虑同一个模式串可能出现多次。",
                    "朴素算法从文本的每一个可能起点尝试匹配模式串，逐字符比较。最坏情况下会进行 O(nm) 次比较，例如文本和模式串都由大量相同字符组成，直到末尾才发生失配。",
                    "KMP 的关键不是减少模式串本身的字符数量，而是利用已经比较过的信息。当某个位置失配时，已匹配部分中可能仍有一段后缀等于模式串的前缀，这段信息可以保留下来继续比较。",
                    "本课使用 std::string，内部下标从 0 开始。若题目要求输出从 1 开始的位置，输出时再加 1，不要把内部下标和题目位置混为一谈。",
                ],
            },
            {
                "heading": "二、前缀、后缀与 border",
                "paragraphs": [
                    "字符串 s 的前缀是从 s[0] 开始的一段连续字符；后缀是以 s 最后一个字符结束的一段连续字符。真前缀和真后缀都不能等于整个字符串本身。",
                    "如果一段字符串既是 s 的真前缀，又是 s 的真后缀，就称它为 s 的 border。KMP 使用 border 描述已经匹配部分中仍可复用的信息。",
                    "例如字符串 ababa 的真前缀有 a、ab、aba、abab，真后缀有 a、ba、aba、baba。最长的相等真前缀和真后缀是 aba，长度为 3。",
                    "注意 border 比较的是字符序列是否完全相同，不是字符集合相同，也不是只比较首尾两个字符。",
                ],
            },
            {
                "heading": "三、前缀函数 pi：把 border 长度记录下来",
                "paragraphs": [
                    "对模式串 pattern，pi[i] 表示子串 pattern[0..i] 的最长相等真前缀和真后缀的长度。由于是真前缀，pi[i] 最大只能是 i，而不可能是 i+1。",
                    "计算 pi 时从左到右处理。设 j=pi[i-1]，它代表前一个前缀的最长 border 长度。若 pattern[i] 与 pattern[j] 相等，就可以把 border 延长一位，令 pi[i]=j+1。",
                    "若两字符不相等，就不能把 j 直接减一。应把 j 回退到 pi[j-1]，因为更短的可行 border 必须是当前 border 的 border。重复回退，直到字符能够匹配或 j 变成 0。",
                    "例如 pattern 为 ababa 时，pi 数组为 0 0 1 2 3。每个位置的 pi 值都可以通过列出真前缀和真后缀进行手工核对。",
                ],
                "code": """#include <iostream>
#include <string>
#include <vector>

std::vector<int> prefix_function(const std::string& pattern) {
    int m = static_cast<int>(pattern.size());
    std::vector<int> pi(m, 0);
    for (int i = 1; i < m; ++i) {
        int j = pi[i - 1];
        while (j > 0 && pattern[i] != pattern[j]) {
            j = pi[j - 1];
        }
        if (pattern[i] == pattern[j]) ++j;
        pi[i] = j;
    }
    return pi;
}

int main() {
    std::string pattern;
    std::getline(std::cin, pattern);
    std::vector<int> pi = prefix_function(pattern);
    for (int i = 0; i < static_cast<int>(pi.size()); ++i) {
        if (i > 0) std::cout << ' ';
        std::cout << pi[i];
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "ababa",
                "output": "0 0 1 2 3",
            },
            {
                "heading": "四、KMP 匹配：失配时只回退模式串指针",
                "paragraphs": [
                    "匹配时用 i 扫描文本串，用 j 表示当前已经匹配的模式串前缀长度。若 text[i] 与 pattern[j] 相等，就同时向前推进；若不相等，则利用 j=pi[j-1] 缩短已匹配前缀长度，再尝试比较当前文本字符。",
                    "为什么文本指针 i 不回退？因为前面已经确认的字符信息告诉我们，模式串中只有某些后缀仍可能成为匹配前缀。KMP 保留这段信息，避免重新比较已经确定不可能的起点。",
                    "当 j 变成 0 仍不匹配时，当前文本字符不可能匹配模式串首字符以外的任何位置，i 向前移动即可。实现时要先判断 j>0 再访问 pi[j-1]，避免数组越界。",
                    "当 j==m 时，说明找到一次完整匹配。记录起点 i-m+1，然后令 j=pi[j-1] 继续搜索。这个回退非常重要，它可以保留重叠匹配，例如文本 ababa 中模式 aba 出现在位置 1 和 3。",
                ],
                "code": """#include <iostream>
#include <string>
#include <vector>

std::vector<int> prefix_function(const std::string& pattern) {
    int m = static_cast<int>(pattern.size());
    std::vector<int> pi(m, 0);
    for (int i = 1; i < m; ++i) {
        int j = pi[i - 1];
        while (j > 0 && pattern[i] != pattern[j]) {
            j = pi[j - 1];
        }
        if (pattern[i] == pattern[j]) ++j;
        pi[i] = j;
    }
    return pi;
}

int main() {
    std::string text, pattern;
    std::getline(std::cin, text);
    std::getline(std::cin, pattern);

    if (pattern.empty()) {
        std::cout << 0 << std::endl;
        return 0;
    }

    std::vector<int> pi = prefix_function(pattern);
    std::vector<int> positions;
    int j = 0;
    for (int i = 0; i < static_cast<int>(text.size()); ++i) {
        while (j > 0 && text[i] != pattern[j]) {
            j = pi[j - 1];
        }
        if (text[i] == pattern[j]) ++j;
        if (j == static_cast<int>(pattern.size())) {
            positions.push_back(i - j + 2);
            j = pi[j - 1];
        }
    }

    std::cout << positions.size() << std::endl;
    for (int i = 0; i < static_cast<int>(positions.size()); ++i) {
        if (i > 0) std::cout << ' ';
        std::cout << positions[i];
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "ababa\naba",
                "output": "2\n1 3",
            },
            {
                "heading": "五、为什么 KMP 是线性时间",
                "paragraphs": [
                    "前缀函数的计算过程中，i 每次只向前移动一位；j 在匹配时增加，在失配时通过 pi[j-1] 回退。虽然 while 循环可能在某一步执行多次，但 j 的增加和回退总次数受字符串长度线性约束，因此计算 pi 的总时间为 O(m)。",
                    "匹配阶段中，文本指针 i 从 0 单调增加到 n-1，不会回退。模式指针 j 最多随 i 增加而增加，并通过前缀函数回退；所有回退的总次数也为 O(n)。",
                    "因此 KMP 总时间复杂度为 O(n+m)，辅助空间主要是长度为 m 的 pi 数组，空间复杂度为 O(m)。这比朴素算法最坏 O(nm) 更适合长文本和长模式串。",
                    "复杂度分析要看整个过程的指针总移动次数，不能因为代码里出现 while 循环就直接认定为 O(nm)。",
                ],
            },
            {
                "heading": "六、重叠匹配、无匹配与边界处理",
                "paragraphs": [
                    "模式串可能在文本中重叠出现。匹配成功后若把 j 设为 0，就会丢弃已经匹配后缀中的 border 信息，可能漏掉下一次匹配。正确做法是 j=pi[j-1]。",
                    "模式串比文本长时，不可能出现匹配，算法自然输出 0 次。模式串只出现一次或完全不出现，也应输出一致的结果格式。",
                    "空模式串在不同题目中的定义可能不同。本课示例将空模式串作为输入保护，输出 0 次匹配；正式解题时应按题目约定处理，不要擅自假设。",
                    "若题目只需要判断是否存在，可以找到第一次匹配后提前结束；若需要所有位置，则必须继续执行重叠回退并收集全部起点。",
                ],
            },
            {
                "heading": "七、常见写法与调试方法",
                "paragraphs": [
                    "建议先独立写出 prefix_function，再单独写匹配循环。不要把两个阶段混在一个复杂循环中，否则容易同时出现 pi 构造和匹配回退错误。",
                    "调试前缀函数时，对每个 i 手工列出 pattern[0..i] 的真前缀和真后缀，确认 pi[i] 是最长相等长度。调试匹配时，记录 i、j、text[i]、pattern[j] 和每次回退后的 j。",
                    "最容易出错的位置是 j==0 时的失配处理、j==m 后的重叠回退、以及把匹配起点 i-j+1 转换为题目要求的下标。示例使用 1-based 位置，因此记录值为 i-j+2。",
                    "若模式串或文本允许空格，使用 getline 读入整行；若题目明确保证不含空格，也可以使用 cin。读入方式必须与题目格式一致。",
                ],
            },
            {
                "heading": "八、实现检查与知识总结",
                "paragraphs": [
                    "前缀函数 pi 的每个值都满足 0≤pi[i]≤i。pi[0] 必须为 0，因为单个字符没有非空真前后缀。",
                    "前缀函数回退使用 pi[j-1]，不是 pi[j]，也不是 j-1。匹配循环在访问 pattern[j] 前必须保证 j 小于模式串长度；完整匹配后要立即回退。",
                    "KMP 允许字符重复，也能找到重叠匹配。算法不要求字符集是字母表，只要求字符能够比较相等；std::string 中的 char 比较即可用于常见字节字符串题目。",
                    "最终记住三个量：文本指针 i 不回退；模式指针 j 通过 pi 回退；匹配成功后也通过 pi[j-1] 继续寻找重叠答案。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把前缀函数 pi[i] 理解成最长公共前缀的任意长度。",
                "why": "pi[i] 有严格定义：子串 pattern[0..i] 的最长相等真前缀和真后缀长度。",
                "fix": "逐一检查真前缀与真后缀，并选择最长的相等长度；真前缀不能等于整个子串。",
            },
            {
                "mistake": "失配时直接令 j=0。",
                "why": "已经匹配部分中可能有非空 border，直接清零会丢失可复用的信息。",
                "fix": "使用 j=pi[j-1] 回退，直到能够继续匹配或 j 变成 0。",
            },
            {
                "mistake": "失配时使用 j=pi[j]。",
                "why": "当前已经匹配的是 pattern[0..j-1]，应查询这个前缀末尾的 pi[j-1]。",
                "fix": "确认 j 表示已匹配长度，因此回退表达式是 pi[j-1]。",
            },
            {
                "mistake": "j==0 且字符失配时仍访问 pi[j-1]。",
                "why": "j-1 会变成 -1，造成数组越界。",
                "fix": "while 条件先判断 j>0，再比较字符；j 为 0 时直接尝试匹配模式串首字符。",
            },
            {
                "mistake": "完整匹配后把 j 设为 0。",
                "why": "这会丢掉模式串自身的 border 信息，漏掉重叠出现。",
                "fix": "记录答案后执行 j=pi[j-1]，继续寻找下一次匹配。",
            },
            {
                "mistake": "把 pi[i] 写成最长相等前后缀的结束下标。",
                "why": "pi[i] 保存的是长度，不是下标；长度与下标相差 1。",
                "fix": "统一用长度定义 pi；例如长度为 3 的 border 对应结束下标 2。",
            },
            {
                "mistake": "输出匹配位置时混淆 0-based 与 1-based。",
                "why": "C++ 字符串下标从 0 开始，但题目可能要求从 1 开始的位置。",
                "fix": "内部起点为 i-m+1；若输出 1-based 位置，再加 1。",
            },
            {
                "mistake": "只在匹配成功后停止，忽略题目要求输出全部位置。",
                "why": "题目可能要求所有出现位置，且匹配可能重叠。",
                "fix": "匹配成功后回退 j 并继续扫描文本，直到 i 到达文本末尾。",
            },
            {
                "mistake": "看到 while 循环就把 KMP 复杂度判断为 O(nm)。",
                "why": "i 单调前进，j 的增加和回退总次数受字符串长度线性约束。",
                "fix": "从指针总移动次数分析，前缀函数 O(m)，匹配 O(n)，总计 O(n+m)。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-kmp-ex1",
                "level": "基础巩固",
                "prompt": "求字符串 aaaa 的前缀函数数组。",
                "input": "",
                "output": "0 1 2 3",
                "hint": "每个长度至少为 2 的前缀，其最长 border 都是去掉最后一个字符后的前缀。",
            },
            {
                "id": "intermediate-kmp-ex2",
                "level": "综合应用",
                "prompt": "在文本 ababa 中查找模式串 aba，输出所有从 1 开始的位置。",
                "input": "",
                "output": "1 3",
                "hint": "第一次匹配后，模式串还有长度为 1 的 border，因此下一次匹配可以重叠。",
            },
            {
                "id": "intermediate-kmp-ex3",
                "level": "迁移挑战",
                "prompt": "模式串为 ababaca，已匹配前 5 个字符 abab a 后发生失配。说明模式指针应如何利用前缀函数回退，而不是直接清零。",
                "input": "",
                "output": "已匹配前缀为 ababa，其最长 border 为 aba，长度 3，因此 j 从 5 回退到 pi[4]=3。",
                "hint": "回退到已匹配部分的最长 border 长度，保留仍可能匹配的后缀。",
            },
        ],
        "summary": [
            "KMP 用模式串的前缀和后缀信息复用已比较字符，避免朴素匹配反复从头开始。",
            "pi[i] 表示 pattern[0..i] 的最长相等真前缀和真后缀长度。",
            "前缀函数计算失配时令 j=pi[j-1]，而不是 j=0 或 pi[j]。",
            "匹配阶段 i 扫描文本不回退，j 通过前缀函数回退，总时间 O(n+m)。",
            "完整匹配后令 j=pi[j-1]，才能正确找到重叠出现。",
            "内部下标从 0 开始，输出题目要求的位置时再转换为 1-based。",
        ],
        "mastery_check": [
            "我能区分前缀、后缀、真前缀、真后缀和 border。",
            "我能准确解释 pi[i] 表示的最长相等真前后缀长度。",
            "我能手工计算短字符串的前缀函数。",
            "我能解释失配时为什么回退到 pi[j-1]。",
            "我能写出不会访问 pi[-1] 的前缀函数循环。",
            "我能实现 KMP 并输出所有匹配位置。",
            "我能处理重叠匹配、无匹配和模式串长于文本的情况。",
            "我能区分 0-based 内部起点与 1-based 输出位置。",
            "我能说明 KMP 总时间复杂度为 O(n+m)。",
        ],
        "luogu_problems": [],
        "teacher_note": "课堂不要让学生直接背 KMP 模板。先手算 border 和 pi 数组，再用 i、j 指针逐步模拟失配回退，最后用 ababa/aba 说明重叠匹配。洛谷映射尚未逐题核验，保持空映射。",
    }
]
