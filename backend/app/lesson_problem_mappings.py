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
                "题目要求保存固定数量的数据并逐个检查，适合练习一维数组的输入、"
                "顺序遍历和条件计数。"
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
        }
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
