"""Reviewed, minimal Luogu practice metadata attached to published lessons.

Only original teaching notes and public problem identifiers/links are stored here.
Problem statements, samples and editorials are not copied.
"""

VERIFIED_LUOGU_PROBLEMS = {
    "beginner.cpp.input_output.lesson-01": [
        {
            "problem_id": "P1001",
            "title": "A+B Problem",
            "url": "https://www.luogu.com.cn/problem/P1001",
            "practice_level": "基础巩固",
            "difficulty": "基础",
            "difficulty_basis": "本站教学分层判断；不冒充洛谷官方难度标记",
            "recommendation_reason": (
                "题目要求读入两个可能为负数的整数并输出它们的和，直接练习 cin 的连续读取、"
                "cout 的结果输出、计算表达式 a + b 和严格遵守评测输出格式；数据范围保证 int 可安全保存两个输入值及其和。"
            ),
            "learning_goals": [
                "使用 cin >> a >> b 连续读取两个以空格分隔的整数。",
                "理解输入数据允许为负数，不能把变量初始化为只处理正数的逻辑。",
                "根据题目数据范围选择 int，并说明两个输入数之和仍在 int 范围内。",
                "使用 cout 输出 a + b，不输出提示语或其他多余内容。",
                "检查正数、负数、零和较大绝对值输入。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验 P1001/A+B Problem 标题、两个空格分隔整数的输入、输出 a+b、允许负数及 -10^9≤a,b≤10^9 数据范围",
            "verified_at": "2026-12-24",
        }
    ],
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
    "beginner.cpp.string.lesson-01": [
        {
            "problem_id": "P5705",
            "title": "〖深基2.例7〗数字反转",
            "url": "https://www.luogu.com.cn/problem/P5705",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目输入具有固定的小数格式，要求将包含小数点的整个字符序列反转；"
                "适合练习 std::string 读取、迭代器区间和 std::reverse，"
                "并帮助学生辨别字符串操作与浮点数值运算。"
            ),
            "learning_goals": [
                "按题目保证的格式使用 std::string 读取带小数点的输入。",
                "理解 std::reverse(first, last) 对左闭右开区间原地反转。",
                "正确使用 text.begin() 和 text.end() 表示整个字符串范围。",
                "理解小数点作为字符参与反转，不能把该任务误当作浮点数计算。",
                "检查示例 123.4 -> 4.321，并按题目格式输出结果。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、输入满足 100≤x<1000 且小数点后一位的浮点数、要求反转后输出；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        }
    ],
    "beginner.cpp.branches.lesson-01": [
        {
            "problem_id": "P5712",
            "title": "〖深基3.例4〗Apples",
            "url": "https://www.luogu.com.cn/problem/P5712",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目要求根据苹果数量选择单数 apple 或复数 apples 并输出完整句子；"
                "适合练习 if/else、边界条件 x=0 和 x=1，以及严格格式输出。"
            ),
            "learning_goals": [
                "理解题目明确规定 0 和 1 都使用 apple，数量大于 1 才使用 apples。",
                "把 x == 0 || x == 1 写成单数分支条件。",
                "使用 else 处理其余合法输入。",
                "严格输出题目指定的大小写、标点、空格和句点。",
                "测试 x=0、x=1、x=2 和最大值 x=100。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、0/1 使用单数、其余数量使用复数的输出要求及 0≤x≤100 数据范围；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P5713",
            "title": "〖深基3.例5〗洛谷团队系统",
            "url": "https://www.luogu.com.cn/problem/P5713",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目页标注为入门",
            "recommendation_reason": (
                "题目比较本地配置 5*n 分钟与团队系统 3*n+11 分钟的总耗时；"
                "适合练习固定成本、变动成本建模以及 if/else 的严格大小比较。"
            ),
            "learning_goals": [
                "把本地配置总耗时表示为 5*n，把团队系统总耗时表示为 3*n+11。",
                "区分一次性固定成本 11 分钟与每道题的变动成本。",
                "只有本地总耗时严格更短时才输出 Local，否则输出 Luogu。",
                "测试 n=2、n=5、n=6 和 n=100，确认选择边界。",
                "严格输出 Local 或 Luogu，不添加解释文字。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、每题本地 5 分钟、团队系统每题 3 分钟且一次性增加 11 分钟、严格更短时输出 Local 的要求及 1≤n≤100 数据范围；官方题目页标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P5710",
            "title": "〖深基3.例2〗数的性质",
            "url": "https://www.luogu.com.cn/problem/P5710",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目分别考查两个布尔性质同时成立、至少满足一个、恰好满足一个和都不成立；"
                "适合系统练习复合条件与布尔表达式。"
            ),
            "learning_goals": [
                "把题目给出的两个性质分别保存为 bool 变量。",
                "使用 && 表示同时满足，使用 || 表示至少满足一个。",
                "使用两个 bool 值的不等比较表示恰好一个成立。",
                "使用 !p1 && !p2 表示两个性质都不成立，并理解其与 !(p1 || p2) 等价。",
                "按规定顺序输出四个 0/1 结果，并测试四种真假组合。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、两个性质、四种逻辑组合、输出顺序及 0≤x≤1000 数据范围；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P5711",
            "title": "〖深基3.例3〗闰年判断",
            "url": "https://www.luogu.com.cn/problem/P5711",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目页标注为入门",
            "recommendation_reason": (
                "题目只要求根据年份判断是否为公历闰年并输出 1 或 0；"
                "适合先独立掌握整百年份与 400 倍数规则，再进入 P5716 月份天数综合题。"
            ),
            "learning_goals": [
                "正确表达公历闰年条件：能被 400 整除，或能被 4 整除且不能被 100 整除。",
                "理解逻辑或 || 与逻辑与 && 在复合条件中的作用。",
                "按题意输出数字 1 或 0，不输出 true/false 或提示文字。",
                "测试 1900、2000、2019、2020 等关键年份。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、闰年定义、输入输出要求及 1582≤n≤2020 数据范围；官方题目页标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P5716",
            "title": "〖深基3.例9〗月份天数",
            "url": "https://www.luogu.com.cn/problem/P5716",
            "practice_level": "综合应用",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目页标注为入门",
            "recommendation_reason": (
                "题目需要先识别二月、30 天月份和 31 天月份，再结合公历闰年规则决定二月天数；"
                "直接训练 if、else if、嵌套分支、复合逻辑条件和边界检查。"
            ),
            "learning_goals": [
                "正确表达公历闰年条件：能被 400 整除，或能被 4 整除且不能被 100 整除。",
                "区分二月、4/6/9/11 月和其他合法月份的天数。",
                "使用 if...else if...else 让每个合法月份进入且只进入一个分支。",
                "测试 1900 年 2 月为 28 天、2000 年 2 月为 29 天。",
                "只输出天数，不添加提示文字。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、输入年份与月份、要求考虑闰年、样例及 1583≤y≤2020、1≤m≤12 的数据范围；官方题目页标注难度为入门",
            "verified_at": "2026-12-19",
        },
    ],
    "beginner.cpp.basic_types.lesson-01": [
        {
            "problem_id": "P5704",
            "title": "〖深基2.例6〗字母转换",
            "url": "https://www.luogu.com.cn/problem/P5704",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目要求读入一个小写英文字母并输出对应大写字母，"
                "直接练习 char 的读取、字符处理函数和字符结果输出。"
            ),
            "learning_goals": [
                "区分单个 char 字符与 string 字符串。",
                "读取一个小写英文字母，并将其转换为对应的大写字母。",
                "理解 <cctype> 中 std::toupper 的返回类型为 int，输出字符前应明确转换为 char。",
                "使用 unsigned char 作为 std::toupper 的安全实参，避免负的 signed char 值导致未定义行为。",
                "检查边界字母 a、z，并且不输出提示文字或字符编码数字。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、输入一个小写字母并输出对应大写字母的要求；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P5706",
            "title": "〖深基2.例8〗再分肥宅水",
            "url": "https://www.luogu.com.cn/problem/P5706",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表筛选难度为入门",
            "recommendation_reason": (
                "题目要求进行浮点数除法，并将结果固定输出为三位小数；"
                "同时输出整数计算结果，能直接检验浮点类型、整数与浮点运算区别和格式控制。"
            ),
            "learning_goals": [
                "使用 double 读取可能带小数的总量，使用 int 读取正整数人数。",
                "理解 double 与 int 混合运算时的浮点除法结果。",
                "使用 std::fixed 和 std::setprecision(3) 固定输出三位小数。",
                "理解浮点格式标志不把后续整数输出变成带小数的形式。",
                "检查总量为 0、人数为 1 和结果需要补零等边界情况。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、实数总量与正整数人数输入、两行输出和三位小数要求；洛谷官方题目列表（difficulty=1）列出 P5706 并标注为入门",
            "verified_at": "2026-12-19",
        },
    ],
    "beginner.cpp.operators.lesson-01": [
        {
            "problem_id": "P5703",
            "title": "〖深基2.例5〗苹果采购",
            "url": "https://www.luogu.com.cn/problem/P5703",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目把每人分到的苹果数量与学生人数相乘，直接练习算术乘法运算符；"
                "输入、输出和数据范围清晰，适合作为本课乘法运算的基础巩固。"
            ),
            "learning_goals": [
                "按题意读取每人分到的苹果数量和学生人数两个正整数。",
                "把实际情境转化为 total = each * students 的乘法表达式。",
                "理解乘法运算符 * 的作用，并区分乘法与加法累加。",
                "根据题目保证的输入与答案范围判断 int 足够，不盲目更换类型。",
                "只输出计算结果，不添加提示文字或额外格式。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、两项正整数输入（均不超过 10^9）、乘法求总数的题意和答案保证在 int 范围内；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        }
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
    "beginner.algorithm.sorting.lesson-01": [
        {
            "problem_id": "P5715",
            "title": "〖深基3.例8〗三位数排序",
            "url": "https://www.luogu.com.cn/problem/P5715",
            "practice_level": "基础巩固",
            "difficulty": "入门",
            "difficulty_basis": "洛谷官方题目列表标注为入门",
            "recommendation_reason": (
                "题目只给出三个整数，要求升序输出；直接练习比较、交换和固定步骤的排序正确性。"
            ),
            "learning_goals": [
                "读入三个整数，并按从小到大输出。",
                "依次比较并必要时交换 (a,b)、(a,c)、(b,c)。",
                "理解三次比较后满足 a<=b<=c 的原因。",
                "处理三个数任意排列、存在相等值以及 0 和 100 的边界。",
                "区分固定三个元素的比较交换过程与任意长度数组的通用排序算法。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、三个整数升序输出要求及 0≤a,b,c≤100 数据范围；洛谷官方题目列表标注难度为入门",
            "verified_at": "2026-12-19",
        },
        {
            "problem_id": "P1059",
            "title": "[NOIP 2006 普及组] 明明的随机数",
            "url": "https://www.luogu.com.cn/problem/P1059",
            "practice_level": "迁移挑战",
            "difficulty": "普及−",
            "difficulty_basis": "洛谷官方题目页标注为普及−；高于基础排序概念练习，作为综合迁移挑战而非必做入门题",
            "recommendation_reason": (
                "题目要求对 1 到 1000 范围内的整数去重并升序输出，"
                "直接对应本课计数排序的值域建模，也能综合检查去重、计数数组初始化和有序输出。"
            ),
            "learning_goals": [
                "从题目约束识别值域只有 1 到 1000，判断可使用计数数组或布尔标记数组。",
                "读入每个数时记录是否出现，避免重复值被输出多次。",
                "按数值从小到大遍历值域，利用遍历顺序完成升序输出。",
                "先统计不同数的数量，再按题目要求输出数量和去重后的序列。",
                "区分计数排序与比较排序：本题的小值域使 O(n+K) 的计数方法适用。",
                "检查重复全部相同、所有数均不同以及最小值和最大值边界。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、去重与升序要求、1≤x≤1000、N≤100、输入输出格式；官方题目页难度标注为普及−",
            "verified_at": "2026-12-18",
        },
    ],
    "beginner.algorithm.greedy.lesson-01": [
        {
            "problem_id": "P1803",
            "title": "凌乱的 yyy / 线段覆盖",
            "url": "https://www.luogu.com.cn/problem/P1803",
            "practice_level": "迁移挑战",
            "difficulty": "普及−",
            "difficulty_basis": "本站教学分层判断；洛谷官方题面未显示可确认的难度标签。题目需要结合排序与区间调度贪心，且 n≤10^6，故作为迁移挑战而非基础必做题",
            "recommendation_reason": (
                "题目要求从大量比赛区间中选出最多个互不冲突的区间，"
                "与本课活动选择模型直接对应；实际输入未按结束时间排序，"
                "需要先排序，再按结束时间优先选择可衔接的区间。"
            ),
            "learning_goals": [
                "将比赛时间段抽象为左端点和右端点组成的区间。",
                "理解必须按结束时间从小到大排序，而不是按开始时间排序。",
                "排序后维护上一个已选区间的结束时间，并判断 start≥last_end。",
                "理解相邻区间端点相等时可以连续参加，避免误用严格大于号。",
                "根据 n≤10^6 使用 O(n log n) 排序和 O(n) 扫描，避免 O(n²) 两两比较。",
                "检查 n=1、区间完全重叠、区间首尾相接和所有区间互不冲突等情况。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、最多选择互不冲突比赛的目标、输入输出格式及 1≤n≤10^6、0≤a_i<b_i≤10^6 数据范围；难度按本站教学分层判断，未冒称官方标签",
            "verified_at": "2026-12-18",
        }
    ],
    "beginner.algorithm.binary_search.lesson-01": [
        {
            "problem_id": "P2249",
            "title": "〖深基13.例1〗查找",
            "url": "https://www.luogu.com.cn/problem/P2249",
            "practice_level": "迁移挑战",
            "difficulty": "普及−",
            "difficulty_basis": "洛谷官方题目页标注为普及−；高于基础练习，作为本课迁移挑战而非必做入门题",
            "recommendation_reason": (
                "题目在单调不减序列中进行多次查询，并要求返回目标值第一次出现的 1-based 编号；"
                "直接对应本课的 lower_bound 边界思想，同时训练重复元素处理、未命中判断和下标转换。"
            ),
            "learning_goals": [
                "确认输入序列单调不减，理解二分查找依赖的有序性前提。",
                "对每次查询寻找第一个不小于目标值的位置，保证重复元素返回第一次出现的位置。",
                "检查候选位置是否仍在序列范围内，并确认元素值等于查询值，否则输出 -1。",
                "把 C++ 从 0 开始的数组下标转换为题目要求的从 1 开始的编号。",
                "根据 n≤10^6、m≤10^5 的规模使用快速输入输出，避免逐次线性查找。",
                "分析预处理存储 O(n)、每次查询 O(log n) 的时间复杂度，总查询复杂度 O(m log n)。",
            ],
            "verification_status": "verified",
            "verification_source": "洛谷官方题目页核验题号、标题、单调不减序列、首次出现的 1-based 编号、未命中输出 -1、输入输出格式和 n≤10^6、m≤10^5 数据范围；官方题目页难度标注为普及−",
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
