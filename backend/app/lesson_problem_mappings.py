"""Reviewed, minimal Luogu practice metadata attached to published lessons.

Only original teaching notes and public problem identifiers/links are stored here.
Problem statements, samples and editorials are not copied.
"""

VERIFIED_LUOGU_PROBLEMS = {
    "beginner.cpp.arrays.lesson-01": [
        {
            "problem_id": "P1046",
            "title": "[NOIP 2005 普及组] 陶陶摘苹果",
            "url": "https://www.luogu.com.cn/problem/P1046",
            "practice_level": "基础巩固",
            "difficulty": "基础",
            "difficulty_basis": "本站教学分层判断；不冒充洛谷官方难度标记",
            "recommendation_reason": (
                "题目要求保存固定数量的数据并逐个检查，适合练习一维数组的输入、顺序遍历和条件计数。"
            ),
            "learning_goals": [
                "按题目给定数量读入数组元素。",
                "使用循环逐个访问数组元素。",
                "把题意中的可达条件转化为比较表达式并累计答案。",
                "严格按照题目要求输出一个整数。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、题意、输入输出格式及数据范围",
            "verified_at": "2026-12-18",
        },
        {
            "problem_id": "P1427",
            "title": "小鱼的数字游戏",
            "url": "https://www.luogu.com.cn/problem/P1427",
            "practice_level": "综合应用",
            "difficulty": "基础",
            "difficulty_basis": "本站教学分层判断；洛谷官方题目页未提供可确认的难度标记",
            "recommendation_reason": (
                "题目要求先保存一段长度不超过 100 的整数序列，再按相反顺序输出；"
                "适合练习数组存储、循环读入、记录有效元素数量和倒序遍历。"
            ),
            "learning_goals": [
                "使用数组保存数量事先未知但有明确上限的一组整数。",
                "识别输入结束标记，并且不把结束标记作为有效数据保存。",
                "正确记录实际读入的元素个数。",
                "从最后一个有效下标开始倒序遍历数组。",
                "根据题目约定处理输出顺序和空格。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、结束标记、输入输出要求及最多 100 个整数的数据范围",
            "verified_at": "2026-12-18",
        },
    ],
    "beginner.cpp.loops.lesson-01": [
        {
            "problem_id": "P5722",
            "title": "〖深基4.例11〗数列求和",
            "url": "https://www.luogu.com.cn/problem/P5722",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目要求计算 1 到 n 的累加和，并明确禁止直接使用等差数列求和公式；"
                "适合练习 for 循环边界、逐项累加、累加器初始化和循环结束条件。"
            ),
            "learning_goals": [
                "从题目中识别需要重复执行 n 次的累加过程。",
                "正确设置循环变量初值、循环条件和每轮更新。",
                "将累加变量初始化为 0，并在每轮加入当前整数。",
                "根据 n 的范围判断累加结果的数据类型是否足够。",
                "按题目要求只输出最终累加结果。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、禁止使用求和公式的要求、输入输出格式及数据范围；官方题目列表的难度标记",
            "verified_at": "2026-12-18",
        },
        {
            "problem_id": "P5720",
            "title": "〖深基4.例4〗一尺之棰",
            "url": "https://www.luogu.com.cn/problem/P5720",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方英文题目页标注为 Beginner",
            "recommendation_reason": (
                "题目需要反复将当前长度整除以 2，直到长度变为 1；"
                "适合练习 while 循环的结束条件、状态更新、计数器和整数除法向下取整。"
            ),
            "learning_goals": [
                "把“长度变为 1”转化为清晰的循环结束条件。",
                "理解 while 先判断条件、再执行循环体的过程。",
                "每轮更新当前长度，确保程序逐步接近结束条件。",
                "正确记录初始天数和操作次数，避免答案差一天。",
                "检查输入 a=1 时循环体不执行的边界情况。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、木棍长度每次整除 2 并向下取整的规则、输入输出格式及 1≤a≤10^9 数据范围；官方英文页的难度标记",
            "verified_at": "2026-12-18",
        },
        {
            "problem_id": "P5718",
            "title": "〖深基4.例2〗找最小值",
            "url": "https://www.luogu.com.cn/problem/P5718",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方英文题目页标注为 Beginner",
            "recommendation_reason": (
                "题目要求读入 n 个非负整数并求最小值；可以在一次循环中逐个读入，"
                "用条件判断更新当前最小值，无需数组或排序，直接训练循环遍历与状态维护。"
            ),
            "learning_goals": [
                "根据 n 控制循环恰好读取 n 个数据。",
                "使用首个输入值初始化当前最小值，避免错误地固定初始化为 0。",
                "在后续每轮比较当前输入值并按需更新最小值。",
                "理解在线处理只需维护一个当前答案，不必保存全部数据。",
                "检查 n=1 及所有输入值相同等边界情况。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、输入输出要求及 n≤100、0≤a_i≤1000 数据范围；官方英文题目页的 Beginner 难度标记",
            "verified_at": "2026-12-18",
        },
    ],
    "beginner.cpp.nested_loops.lesson-01": [
        {
            "problem_id": "P1428",
            "title": "小鱼比可爱",
            "url": "https://www.luogu.com.cn/problem/P1428",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷题目页标注为入门",
            "recommendation_reason": (
                "需要对每个位置枚举其左侧元素，使用两层循环统计严格小于当前值的元素数量，"
                "直接训练嵌套循环执行顺序和边界控制。"
            ),
            "learning_goals": [
                "理解外层循环固定当前要处理的元素。",
                "使用内层循环只枚举当前位置之前的元素。",
                "正确使用严格小于比较，相等值不计入答案。",
                "分别统计每个位置的答案并保持原顺序输出。",
                "根据 n 不超过 100 的数据范围理解 O(n²) 枚举方法。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页的题号、标题、题意、输入输出格式、数据范围及难度标记",
            "verified_at": "2026-12-18",
        }
    ],
}
