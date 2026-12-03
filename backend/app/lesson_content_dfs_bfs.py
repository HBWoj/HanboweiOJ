"""Beginner lesson on DFS and BFS graph traversal."""

GRAPH_TRAVERSAL_LESSONS = [
    {
        "id": "beginner.algorithm.dfs_bfs.lesson-01",
        "knowledge_point_id": "beginner.algorithm.dfs_bfs",
        "title": "图的遍历：深度优先搜索 DFS 与广度优先搜索 BFS",
        "stage": "beginner",
        "difficulty": 5,
        "duration_minutes": 70,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [15],
            "knowledge": "认识 DFS、BFS 的基本过程和适用场景。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解图的顶点、边和邻接表。",
            "会使用递归函数。",
            "理解 stack 和 queue 的基本特点。",
        ],
        "objectives": [
            "理解图遍历需要访问图中的顶点并避免重复访问。",
            "理解 visited 标记数组的用途。",
            "能使用递归实现深度优先搜索 DFS。",
            "能使用队列实现广度优先搜索 BFS。",
            "理解 DFS 更深入地探索一条路径，BFS 按层扩展。",
            "能判断图不连通时需要从多个未访问顶点继续遍历。",
            "理解邻接表遍历的时间复杂度通常为 O(n+m)。",
        ],
        "core_idea": "DFS 尽可能沿着一条路向深处探索，再回退；BFS 先访问离起点近的顶点，再逐层向外扩展。两种遍历都需要 visited 标记避免重复访问。",
        "classroom_exercises": [
            "在给定邻接表和起点的情况下，手动写出 DFS 的访问顺序。",
            "使用队列画出 BFS 的入队和出队过程，并标记每个顶点何时 visited。",
        ],
        "next_lesson": "Flood Fill：使用搜索遍历网格中的连通区域。",
        "sections": [
            {
                "heading": "一、为什么图遍历需要 visited",
                "paragraphs": [
                    "图中可能有环，一个顶点也可能与多个顶点相连。如果遍历时不记录访问状态，程序可能重复访问同一个顶点，甚至在环中不断绕行。",
                    "visited 数组用来记录某个顶点是否已经访问。准备访问一个顶点时，先检查它是否已经访问；如果访问过就跳过。",
                    "图可能不连通。从一个起点出发只能访问它所在的连通部分；若要遍历整张无向图，需要再检查其他顶点，并从尚未访问的顶点开始新的搜索。",
                ],
            },
            {
                "heading": "二、深度优先搜索 DFS",
                "paragraphs": [
                    "DFS 的思想是：访问当前顶点，然后依次尝试它的邻居；遇到尚未访问的邻居，就继续深入搜索。",
                    "递归实现时，函数先标记当前顶点并处理它，再遍历邻接表中的邻居，对未访问的邻居递归调用 DFS。",
                    "邻居的遍历顺序会影响访问序列。只要遵守图的连接关系和 visited 规则，不同邻接表顺序可能得到不同但都正确的 DFS 序列。",
                ],
                "code": "#include <iostream>\n#include <vector>\n\nstd::vector<std::vector<int>> graph(4);\nbool visited[4] = {};\n\nvoid dfs(int u) {\n    visited[u] = true;\n    std::cout << u << ' ';\n    for (int v : graph[u]) {\n        if (!visited[v]) {\n            dfs(v);\n        }\n    }\n}\n\nint main() {\n    graph[0] = {1, 2};\n    graph[1] = {0, 3};\n    graph[2] = {0, 3};\n    graph[3] = {1, 2};\n    dfs(0);\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "0 1 3 2",
            },
            {
                "heading": "三、广度优先搜索 BFS",
                "paragraphs": [
                    "BFS 的思想是从起点开始，先访问距离起点较近的顶点，再访问更远的顶点，像水波一样一层一层向外扩展。",
                    "BFS 使用队列：先把起点标记为已访问并入队；每次取出队首顶点，再把它所有尚未访问的邻居标记并入队。",
                    "入队时就标记 visited，可以避免同一个顶点被多个邻居重复加入队列。对于无权图，BFS 还可以求起点到各顶点的最少边数。",
                ],
                "code": "#include <iostream>\n#include <queue>\n#include <vector>\n\nint main() {\n    std::vector<std::vector<int>> graph(4);\n    graph[0] = {1, 2};\n    graph[1] = {0, 3};\n    graph[2] = {0, 3};\n    graph[3] = {1, 2};\n\n    bool visited[4] = {};\n    std::queue<int> q;\n    visited[0] = true;\n    q.push(0);\n    while (!q.empty()) {\n        int u = q.front();\n        q.pop();\n        std::cout << u << ' ';\n        for (int v : graph[u]) {\n            if (!visited[v]) {\n                visited[v] = true;\n                q.push(v);\n            }\n        }\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "0 1 2 3",
            },
            {
                "heading": "四、DFS 和 BFS 的区别",
                "paragraphs": [
                    "DFS 使用递归或显式栈，优先深入当前路径；BFS 使用队列，按照离起点的层数逐步扩展。",
                    "在无权图中，BFS 第一次到达某个顶点时，得到的是从起点到它的最少边数路径。DFS 不保证第一次找到的路径最短。",
                    "两种搜索都需要 visited，并且都可以通过邻接表访问邻居。选择哪一种取决于题目要解决的问题。",
                ],
            },
            {
                "heading": "五、遍历不连通图和复杂度",
                "paragraphs": [
                    "如果只调用 dfs(0) 或从顶点 0 开始 BFS，可能无法访问其他连通分量。遍历整张图时，可以从 0 到 n-1 检查每个顶点，遇到未访问顶点就启动一次搜索。",
                    "使用邻接表时，每个顶点最多被访问一次，每条边也只会在遍历邻接表时被检查有限次，因此 DFS 和 BFS 的时间复杂度通常为 O(n+m)。",
                    "递归 DFS 的调用深度可能达到顶点数量，数据规模很大时要考虑递归栈空间；必要时可以使用显式栈实现 DFS。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "遍历时没有使用 visited 标记。",
                "why": "图可能有环，顶点也可能被多个邻居连接，容易重复访问。",
                "fix": "访问顶点时及时标记，并在继续搜索前检查标记。",
            },
            {
                "mistake": "BFS 在出队时才标记 visited。",
                "why": "同一个顶点可能被多个相邻顶点重复加入队列。",
                "fix": "在顶点第一次入队时就标记为已访问。",
            },
            {
                "mistake": "把 DFS 和 BFS 的数据结构弄反。",
                "why": "DFS 体现深入探索，常用递归或栈；BFS 按层扩展，使用队列。",
                "fix": "记住 DFS 用栈的后进先出思想，BFS 用队列的先进先出思想。",
            },
            {
                "mistake": "认为 DFS 第一次找到的路径一定最短。",
                "why": "DFS 不按路径长度逐层扩展。",
                "fix": "无权图求最少边数时优先考虑 BFS。",
            },
            {
                "mistake": "只从一个起点搜索就认为访问了整张图。",
                "why": "图可能不连通，一个起点只能访问它所在的连通部分。",
                "fix": "若题目要求遍历整张图，循环检查所有顶点并启动未访问部分。",
            },
            {
                "mistake": "BFS 没有在入队前标记顶点。",
                "why": "同一顶点可能被重复入队，增加工作量并干扰处理。",
                "fix": "发现未访问邻居时，先标记，再入队。",
            },
            {
                "mistake": "忽略递归 DFS 可能产生很深的调用链。",
                "why": "长链图可能导致递归深度过大。",
                "fix": "结合顶点数量估计深度，必要时使用显式栈。",
            },
        ],
        "exercises": [
            {
                "id": "dfs-bfs-ex1",
                "level": "基础",
                "prompt": "DFS 通常使用递归或哪一种数据结构来模拟深入探索？",
                "input": "",
                "output": "栈",
                "hint": "栈是后进先出。",
            },
            {
                "id": "dfs-bfs-ex2",
                "level": "基础",
                "prompt": "BFS 通常使用哪一种数据结构来按层扩展顶点？",
                "input": "",
                "output": "队列",
                "hint": "队列是先进先出。",
            },
            {
                "id": "dfs-bfs-ex3",
                "level": "提高一点",
                "prompt": "在无权图中，若要寻找从起点到目标点经过最少边数的路径，通常优先使用 DFS 还是 BFS？",
                "input": "",
                "output": "BFS",
                "hint": "BFS 按距离层数逐步扩展。",
            },
        ],
        "summary": [
            "图遍历访问顶点时需要 visited 防止重复访问。",
            "DFS 尽可能深入，常用递归或栈实现。",
            "BFS 使用队列，按层扩展顶点。",
            "BFS 在无权图中可以求起点到各点的最少边数。",
            "不连通图需要从多个未访问顶点启动搜索。",
            "邻接表下 DFS 和 BFS 的时间复杂度通常为 O(n+m)。",
            "递归 DFS 要注意最大深度和调用栈空间。",
        ],
        "mastery_check": [
            "我知道为什么图遍历需要 visited。",
            "我能解释 DFS 的深入搜索过程。",
            "我能使用递归写出简单 DFS。",
            "我能解释 BFS 的逐层扩展过程。",
            "我能使用队列写出简单 BFS。",
            "我知道无权图最短边数路径通常使用 BFS。",
            "我会处理不连通图并考虑递归深度。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课使用固定小图演示 DFS/BFS，明确邻接表顺序会影响访问序列。最短路、Flood Fill 和复杂图论模型留到后续专题；洛谷题号待核验。",
    }
]
