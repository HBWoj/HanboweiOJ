"""Reviewed curriculum index mapped to the 2025 CCF NOI syllabus.

Titles and descriptions here are concise, original learning labels rather than
reproductions of the syllabus. Every item keeps its source page and difficulty
coefficient so teachers can audit the mapping before lessons are published.
"""

from copy import deepcopy

SYLLABUS_VERSION = "CCF-NOI-2025"

STAGES = [
    {
        "id": "beginner",
        "title": "入门级",
        "order": 1,
        "difficulty_range": [1, 5],
        "source_pages": [9, 18],
        "description": "建立计算机基础、C++ 编程、基础数据结构、常见算法与数学基础。",
    },
    {
        "id": "intermediate",
        "title": "提高级",
        "order": 2,
        "difficulty_range": [5, 8],
        "source_pages": [19, 25],
        "description": "拓展 C++、数据结构、图论、动态规划、字符串算法与进阶数学。",
    },
    {
        "id": "noi",
        "title": "NOI级",
        "order": 3,
        "difficulty_range": [8, 10],
        "source_pages": [26, 31],
        "description": "覆盖高级数据结构、复杂算法模型、图论与高等数学主题。",
    },
]

# id, title, domain, difficulty, source page, concise learning focus
_RAW_POINTS = [
    ("beginner.computer.architecture", "计算机基本组成", "计算机基础", 1, 9, "认识 CPU、内存和输入输出设备如何协同工作。"),
    ("beginner.computer.operating_systems", "操作系统基础", "计算机基础", 1, 9, "了解 Windows、Linux 的基本概念和常见操作。"),
    ("beginner.computer.networks", "网络与互联网", "计算机基础", 1, 9, "理解计算机网络和互联网的基本用途。"),
    ("beginner.computer.history", "计算机发展与用途", "计算机基础", 1, 9, "了解计算机发展历程及典型应用。"),
    ("beginner.noi.history", "NOI活动概览", "竞赛基础", 1, 9, "了解 NOI 系列活动的历史与基本规则。"),
    ("beginner.computer.bits_bytes", "位与字节", "计算机基础", 1, 9, "理解 bit、byte 及常见容量单位。"),
    ("beginner.cpp.toolchain", "编译与运行流程", "编程环境", 1, 9, "认识源代码、编译器、可执行程序和运行过程。"),
    ("beginner.computer.files", "文件与目录操作", "编程环境", 1, 9, "掌握创建、复制、移动和删除文件及目录。"),
    ("beginner.cpp.ide", "集成开发环境", "编程环境", 1, 9, "熟悉常见 C++ IDE 的基本操作。"),
    ("beginner.cpp.gpp", "g++编译器入门", "编程环境", 1, 9, "了解 g++ 的基本编译方式。"),
    ("beginner.cpp.identifiers", "标识符与表达式", "C++基础", 1, 10, "认识关键字、标识符、常量、变量、字符串和表达式。"),
    ("beginner.cpp.constants_variables", "常量与变量", "C++基础", 1, 10, "掌握变量和常量的命名、定义、赋值与作用范围。"),
    ("beginner.cpp.headers_namespaces", "头文件与命名空间", "C++基础", 2, 10, "理解头文件和命名空间的用途。"),
    ("beginner.cpp.build_debug", "编辑、编译与调试", "C++基础", 2, 10, "了解编辑、编译、运行、解释错误和调试的区别。"),
    ("beginner.cpp.basic_types", "基本数据类型", "C++基础", 1, 10, "使用 int、long long、float、double、char 和 bool。"),
    ("beginner.cpp.input_output", "输入与输出", "C++基础", 1, 10, "使用 cin、cout 及常见格式化输入输出。"),
    ("beginner.cpp.branches", "分支结构", "程序结构", 2, 10, "使用 if、switch 和多层条件完成判断。"),
    ("beginner.cpp.loops", "循环结构", "程序结构", 2, 10, "使用 for、while 和 do-while 控制重复过程。"),
    ("beginner.cpp.nested_loops", "多层循环", "程序结构", 3, 10, "理解循环嵌套、执行顺序和循环次数。"),
    ("beginner.cpp.operators", "基本运算符", "C++基础", 1, 10, "掌握算术、关系和逻辑运算。"),
    ("beginner.cpp.increment", "自增与自减", "C++基础", 1, 10, "理解 ++、-- 的使用位置与表达式结果。"),
    ("beginner.cpp.conditional", "条件运算符", "C++基础", 1, 10, "使用条件运算符表达简单的二选一结果。"),
    ("beginner.cpp.bitwise", "位运算基础", "C++基础", 2, 10, "认识按位与、或、非、异或和移位。"),
    ("beginner.cpp.math_functions", "常用数学函数", "C++基础", 3, 10, "使用绝对值、取整、平方根及常见数学函数。"),
    ("beginner.cpp.program_design", "结构化程序设计", "程序结构", 1, 10, "理解顺序、选择、循环及自顶向下的设计方法。"),
    ("beginner.cpp.flowcharts", "流程图与算法描述", "程序结构", 2, 11, "用流程图和自然语言描述程序步骤。"),
    ("beginner.cpp.arrays", "一维数组", "C++基础", 1, 11, "定义数组、访问下标并完成输入输出和遍历。"),
    ("beginner.cpp.multidimensional_arrays", "多维数组", "C++基础", 3, 11, "使用二维及更高维数组组织数据。"),
    ("beginner.cpp.char_arrays", "字符数组", "字符串", 2, 11, "理解字符数组及其常见处理方式。"),
    ("beginner.cpp.string", "string字符串", "字符串", 2, 11, "使用 string 保存、访问和处理文本。"),
    ("beginner.cpp.functions", "函数定义与调用", "程序结构", 2, 11, "理解函数、形参、实参、返回值和调用过程。"),
    ("beginner.cpp.parameters", "值传递与引用传递", "程序结构", 3, 11, "区分值传递和引用传递对变量的影响。"),
    ("beginner.cpp.scope", "变量作用域", "C++基础", 2, 11, "理解局部变量、全局变量和作用范围。"),
    ("beginner.cpp.recursion", "递归函数", "算法基础", 2, 11, "理解递归出口、递归关系和调用过程。"),
    ("beginner.cpp.struct", "结构体", "C++基础", 3, 11, "用结构体组织多个相关字段。"),
    ("beginner.cpp.union", "联合体", "C++基础", 3, 11, "了解联合体成员共享存储空间的特点。"),
    ("beginner.cpp.pointers", "指针基础", "C++基础", 4, 11, "理解地址、指针变量及常见指针访问方式。"),
    ("beginner.cpp.references", "引用基础", "C++基础", 5, 11, "理解引用与变量之间的绑定关系。"),
    ("beginner.cpp.files", "文件读写", "C++基础", 2, 11, "了解文本文件、二进制文件及基本读写操作。"),
    ("beginner.cpp.stl_basics", "常用STL工具", "C++基础", 3, 12, "认识 min、max、swap、sort 等常用工具。"),
    ("beginner.cpp.stl_containers", "基础STL容器", "C++基础", 4, 12, "认识 stack、queue、list 和 vector 的基本用途。"),
    ("beginner.ds.linked_list", "链表", "数据结构", 3, 12, "理解结点、指针连接及链表的基本操作。"),
    ("beginner.ds.stack", "栈", "数据结构", 3, 12, "理解后进先出及入栈、出栈操作。"),
    ("beginner.ds.queue", "队列", "数据结构", 3, 12, "理解先进先出及入队、出队操作。"),
    ("beginner.ds.binary_tree", "二叉树基础", "数据结构", 3, 12, "认识二叉树的定义、性质和常见表示。"),
    ("beginner.ds.tree_traversal", "二叉树遍历", "数据结构", 4, 12, "掌握前序、中序和后序遍历。"),
    ("beginner.ds.special_trees", "常见特殊树", "数据结构", 4, 12, "认识完全二叉树、堆、哈夫曼树和二叉搜索树。"),
    ("beginner.ds.graphs", "图的基本概念", "数据结构", 3, 12, "理解顶点、边及图的常见存储方式。"),
    ("beginner.algorithm.brute_force", "枚举与暴力", "算法", 1, 14, "通过列举候选情况解决小规模问题。"),
    ("beginner.algorithm.simulation", "模拟", "算法", 1, 14, "按照题目规则逐步模拟过程。"),
    ("beginner.algorithm.greedy", "贪心算法", "算法", 3, 14, "理解局部选择策略及其适用条件。"),
    ("beginner.algorithm.divide_conquer", "分治思想", "算法", 4, 14, "将问题拆分为规模更小的子问题。"),
    ("beginner.algorithm.binary_search", "二分查找", "算法", 4, 14, "在满足单调性的范围中逐步缩小搜索区间。"),
    ("beginner.algorithm.doubling", "倍增思想", "算法", 4, 14, "通过逐级扩大步长加速重复操作。"),
    ("beginner.algorithm.prefix_sum", "前缀和", "算法", 3, 14, "预处理累计结果以快速回答区间求和。"),
    ("beginner.algorithm.difference", "差分", "算法", 4, 14, "用差分数组处理区间整体修改。"),
    ("beginner.algorithm.numeric", "数值处理", "算法", 4, 14, "关注数值精度、整数除法和溢出边界。"),
    ("beginner.algorithm.sorting", "基础排序", "算法", 3, 15, "理解冒泡、选择、插入和计数排序。"),
    ("beginner.algorithm.dfs_bfs", "深度与广度优先搜索", "算法", 5, 15, "认识 DFS、BFS 的基本过程和适用场景。"),
    ("beginner.algorithm.flood_fill", "Flood Fill", "算法", 5, 15, "使用搜索遍历网格中的连通区域。"),
    ("beginner.algorithm.dp_intro", "动态规划入门", "算法", 4, 15, "理解状态、转移和边界条件。"),
    ("beginner.algorithm.dp_one_dimensional", "一维动态规划", "算法", 4, 15, "建立一维状态并按顺序计算。"),
    ("beginner.algorithm.knapsack", "基础背包问题", "算法", 5, 15, "认识背包状态及基本转移方式。"),
    ("beginner.algorithm.complexity", "复杂度分析", "算法", 4, 15, "根据数据范围估算时间和空间需求。"),
    ("beginner.math.number_systems", "进制与数制转换", "数学", 1, 16, "理解二、八、十、十六进制及其转换。"),
    ("beginner.math.algebra_geometry", "初等代数与几何", "数学", 1, 16, "使用基础代数和几何知识分析问题。"),
    ("beginner.math.number_theory", "初等数论", "数学", 3, 16, "认识因数、倍数、质数、合数和质因数分解。"),
    ("beginner.math.floor_mod", "取整与模运算", "数学", 3, 16, "理解向下取整、余数和周期性。"),
    ("beginner.math.gcd", "最大公约数", "数学", 3, 16, "使用欧几里得算法求最大公约数。"),
    ("beginner.math.sieve", "筛法", "数学", 3, 16, "认识埃氏筛和线性筛的基本思想。"),
    ("beginner.math.combinatorics", "组合计数基础", "数学", 2, 17, "认识集合、加法原理、乘法原理和排列组合。"),
    ("beginner.math.pascal", "杨辉三角", "数学", 4, 17, "通过递推关系生成组合数表。"),
    ("beginner.math.ascii", "ASCII编码", "数学", 2, 17, "理解字符与整数编码之间的对应关系。"),
    ("intermediate.cpp.linux", "Linux开发工具", "编程环境", 5, 19, "熟悉终端命令、文本编辑器、g++选项、计时和GDB。"),
    ("intermediate.cpp.classes", "类与面向对象基础", "C++进阶", 6, 19, "理解类、成员函数和运算符重载的基本应用。"),
    ("intermediate.cpp.stl_iterators", "STL容器与迭代器", "C++进阶", 5, 19, "理解容器、迭代器及常用泛型工具。"),
    ("intermediate.cpp.stl_associative", "关联式STL容器", "C++进阶", 5, 20, "使用 set、multiset、map 和 multimap。"),
    ("intermediate.cpp.stl_deque", "双端队列与优先队列", "C++进阶", 5, 20, "理解 deque 和 priority_queue 的应用场景。"),
    ("intermediate.ds.monotonic_queue", "单调队列", "数据结构", 5, 20, "维护队列单调性以优化区间问题。"),
    ("intermediate.ds.priority_queue", "优先队列", "数据结构", 6, 20, "使用堆维护动态最值。"),
    ("intermediate.ds.sparse_table", "ST表", "数据结构", 6, 20, "预处理区间信息并回答可重复贡献查询。"),
    ("intermediate.ds.dsu", "并查集", "数据结构", 6, 20, "维护集合合并与连通关系。"),
    ("intermediate.ds.segment_tree", "线段树", "数据结构", 6, 21, "支持区间查询与修改的树形结构。"),
    ("intermediate.ds.trie", "字典树", "数据结构", 6, 21, "组织字符串前缀并支持快速检索。"),
    ("intermediate.ds.balanced_trees", "平衡树概览", "数据结构", 8, 21, "认识 AVL、Treap、Splay 等动态平衡结构。"),
    ("intermediate.graph.connectivity", "图的连通性", "图论", 6, 21, "理解连通分量、强连通分量和二分图。"),
    ("intermediate.graph.shortest_paths", "最短路算法", "图论", 6, 22, "认识 Bellman-Ford、Dijkstra 和 SPFA 等算法。"),
    ("intermediate.graph.mst", "最小生成树", "图论", 6, 22, "使用 Prim 或 Kruskal 构造最小生成树。"),
    ("intermediate.algorithm.kmp", "KMP字符串匹配", "字符串算法", 6, 22, "利用前缀信息加速模式串匹配。"),
    ("intermediate.algorithm.manacher", "Manacher算法", "字符串算法", 7, 22, "在线性时间内处理回文子串问题。"),
    ("intermediate.algorithm.dp_optimization", "动态规划优化", "算法", 7, 23, "学习状态压缩和常见转移优化。"),
    ("intermediate.math.linear_algebra", "线性代数基础", "数学", 6, 24, "认识向量、矩阵及其基本运算。"),
    ("intermediate.math.probability", "概率论基础", "数学", 8, 25, "理解概率、期望、方差和贝叶斯公式。"),
    ("noi.cpp.oop", "面向对象程序设计", "C++进阶", 8, 26, "深入理解面向对象程序设计思想。"),
    ("noi.ds.block_list", "块状链表", "高级数据结构", 8, 26, "理解分块维护动态序列的思想。"),
    ("noi.ds.lct", "动态树LCT", "高级数据结构", 10, 26, "处理动态森林中的路径与连通操作。"),
    ("noi.ds.tree_decomposition", "树链剖分", "高级数据结构", 9, 26, "将树上路径问题转化为序列问题。"),
    ("noi.ds.virtual_tree", "虚树", "高级数据结构", 8, 26, "围绕关键点构建压缩后的树结构。"),
    ("noi.ds.persistent", "可持久化数据结构", "高级数据结构", 8, 27, "维护多个历史版本的数据结构。"),
    ("noi.algorithm.divide_conquer", "高级分治", "高级算法", 8, 27, "运用分治思想处理更复杂的算法模型。"),
    ("noi.algorithm.offline", "离线处理", "高级算法", 8, 27, "调整问题处理顺序以降低维护难度。"),
    ("noi.algorithm.min_cost", "复杂模型优化", "高级算法", 9, 27, "学习复杂模型的构造与优化方法。"),
    ("noi.string.automaton", "字符串自动机", "高级字符串算法", 8, 27, "理解自动机状态及其转移。"),
    ("noi.string.ac", "AC自动机", "高级字符串算法", 8, 27, "同时处理多个模式串匹配。"),
    ("noi.graph.flow", "网络流", "高级图论", 8, 28, "理解网络流模型和常见流算法。"),
    ("noi.graph.matching", "一般图匹配", "高级图论", 10, 28, "研究一般图上的匹配问题。"),
    ("noi.algorithm.complex_dp", "复杂动态规划", "高级算法", 9, 28, "构建和优化复杂状态模型。"),
    ("noi.math.number_theory", "进阶数论", "高等数学", 9, 29, "学习原根、离散对数、卷积和剩余类问题。"),
    ("noi.math.linear_algebra", "高等线性代数", "高等数学", 9, 29, "研究逆矩阵、行列式和线性空间等内容。"),
    ("noi.math.calculus", "微积分与变换", "高等数学", 10, 29, "认识多项式微积分、泰勒级数和快速傅里叶变换。"),
    ("noi.math.information_theory", "信息论基础", "数学与其他", 10, 31, "认识熵、互信息和条件熵等概念。"),
]

KNOWLEDGE_POINTS = [
    {
        "id": point_id,
        "title": title,
        "domain": domain,
        "difficulty": difficulty,
        "source_page": source_page,
        "summary": summary,
        "status": "review",
    }
    for point_id, title, domain, difficulty, source_page, summary in _RAW_POINTS
]


def get_stages() -> list[dict]:
    """Return a detached copy of stage metadata."""
    return deepcopy(STAGES)


def get_knowledge_points(stage: str | None = None) -> list[dict]:
    """Return a detached list of reviewed syllabus mappings."""
    points = KNOWLEDGE_POINTS
    if stage is not None:
        points = [point for point in points if point["id"].startswith(f"{stage}.")]
    return deepcopy(points)


def get_knowledge_point(point_id: str) -> dict | None:
    """Find one knowledge point by its stable identifier."""
    for point in KNOWLEDGE_POINTS:
        if point["id"] == point_id:
            return deepcopy(point)
    return None
