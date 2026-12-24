"""Intermediate lesson: connected components, bipartite graphs, and strongly connected components."""

INTERMEDIATE_GRAPH_CONNECTIVITY_LESSONS = [
    {
        "id": "intermediate.graph.connectivity.lesson-01",
        "knowledge_point_id": "intermediate.graph.connectivity",
        "title": "图的连通性：连通分量、二分图与强连通分量",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 120,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [21],
            "knowledge": "图的连通性：理解连通分量、强连通分量和二分图。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握图的邻接表存储、DFS、BFS 和并查集的提高级学习者",
        "prerequisites": [
            "能用邻接表存储无向图和有向图。",
            "能编写 DFS 或 BFS 遍历，并理解 visited 标记的作用。",
            "理解并查集的 find、unite 和连通分量计数。",
            "能分析 O(V+E) 的图遍历复杂度。",
        ],
        "objectives": [
            "准确区分无向图的连通、连通分量与有向图的强连通关系。",
            "能用 DFS 或 BFS 求无向图的连通分量数量及每个顶点的分量编号。",
            "理解邻接表图遍历为什么是 O(V+E)，并正确处理孤立点和非连通图。",
            "能用并查集维护仅增加边的无向图连通关系，并说明其不支持普通的边删除。",
            "能通过 BFS 或 DFS 二染色判断无向图是否为二分图。",
            "理解二分图与奇环之间的等价关系，并正确处理自环和非连通图。",
            "理解有向图强连通分量（SCC）的定义，区分强连通与弱连通。",
            "能使用 Kosaraju 两遍 DFS 算法求强连通分量，并分析 O(V+E) 时间与空间复杂度。",
        ],
        "core_idea": "连通性描述顶点之间是否存在路径。无向图的连通分量可用 DFS、BFS 或并查集求出；二分图可通过 BFS/DFS 二染色判断；有向图的强连通分量要求分量内任意两点互相可达，可用 Kosaraju 两遍 DFS 在线性时间内求解。",
        "classroom_exercises": [
            "给出一个含孤立点的无向图，手动执行 DFS，按启动 DFS 的顶点顺序标出每个连通分量。",
            "尝试给一个四边形和一个三角形的顶点染两种颜色，观察奇环为什么无法二染色。",
            "给出有向边 1→2、2→1、2→3、3→4、4→3，判断强连通分量并解释单向可达不够构成同一 SCC。",
        ],
        "previous_lesson_id": "intermediate.ds.balanced_trees.lesson-01",
        "next_lesson": "最短路算法：在带权图中计算从起点到其他顶点的最小路径长度。",
        "sections": [
            {
                "heading": "一、连通与连通分量的定义",
                "paragraphs": [
                    "在无向图中，若顶点 u 与 v 之间存在一条路径，就称 u、v 连通。若图中任意两个顶点都连通，图就是连通图；否则是非连通图。",
                    "连通分量是无向图中的一个极大连通顶点集合。“极大”表示不能再加入图中的其他顶点而仍保持连通。一个孤立点本身也是一个连通分量。",
                    "求连通分量时，不能只从顶点 1 启动一次 DFS，因为图可能不连通。应按顶点编号遍历所有点，遇到尚未访问的点就启动一次新的搜索；启动次数就是连通分量数量。",
                ],
            },
            {
                "heading": "二、用 DFS 或 BFS 求无向图连通分量",
                "paragraphs": [
                    "使用邻接表保存每个顶点的邻居。遍历所有顶点 i：若 i 尚未访问，就把分量编号加一，从 i 启动 DFS 或 BFS，并把本次能够到达的所有顶点标记为同一分量。",
                    "每个顶点最多入队或递归访问一次；每条无向边在两个端点的邻接表中各出现一次，因此总时间复杂度为 O(V+E)，空间复杂度为 O(V+E)。",
                    "递归 DFS 的调用深度最坏可能达到 O(V)。若题目顶点数很大且路径可能很长，应考虑使用显式栈的迭代 DFS 或 BFS，避免递归栈风险。",
                ],
                "code": """#include <iostream>
#include <vector>

void dfs(int u, const std::vector<std::vector<int>>& graph,
         std::vector<int>& component, int id) {
    component[u] = id;
    for (int v : graph[u]) {
        if (component[v] == 0) {
            dfs(v, graph, component, id);
        }
    }
}

int main() {
    int n, m;
    std::cin >> n >> m;
    std::vector<std::vector<int>> graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        std::cin >> u >> v;
        graph[u].push_back(v);
        graph[v].push_back(u);
    }

    std::vector<int> component(n + 1, 0);
    int count = 0;
    for (int i = 1; i <= n; ++i) {
        if (component[i] == 0) {
            ++count;
            dfs(i, graph, component, count);
        }
    }
    std::cout << count << '\\n';
    return 0;
}""",
                "input": "6 3\n1 2\n2 3\n4 5",
                "output": "3",
            },
            {
                "heading": "三、BFS 与并查集：两种不同的连通性工具",
                "paragraphs": [
                    "BFS 与 DFS 一样可以求无向图连通分量。BFS 使用队列逐层扩展，适合需要层数或无权最短距离的任务；求连通分量时，两者的渐进复杂度都是 O(V+E)。",
                    "并查集适合边不断加入、只需要判断两点是否连通或统计分量数的场景。每加入一条边 (u,v)，执行 unite(u,v)；若两个端点原本属于不同集合，分量数减一。",
                    "普通并查集不支持删除一条边后动态拆分连通分量。若题目有删边操作，不能直接把删除理解成一次反向 unite；需要其他离线或动态连通性方法。",
                    "选择工具时看操作类型：静态图遍历用 DFS/BFS 简洁；仅增加边的在线连通维护可用并查集；需要路径或分量内结构信息时，单靠并查集通常不够。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>

struct DSU {
    std::vector<int> parent;
    std::vector<int> size;
    int components;

    explicit DSU(int n) : parent(n + 1), size(n + 1, 1), components(n) {
        std::iota(parent.begin(), parent.end(), 0);
    }

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);
        return parent[x];
    }

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) std::swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        --components;
        return true;
    }
};

int main() {
    DSU dsu(5);
    dsu.unite(1, 2);
    dsu.unite(2, 3);
    dsu.unite(4, 5);
    std::cout << dsu.components << '\\n';
    return 0;
}""",
                "input": "",
                "output": "2",
            },
            {
                "heading": "四、二分图：把顶点分成两个集合",
                "paragraphs": [
                    "无向图是二分图，当且仅当可以把所有顶点分成两个不相交的集合 A、B，使每条边的两个端点分别属于 A 和 B。换句话说，每条边都连接不同颜色的顶点。",
                    "可以使用 BFS 或 DFS 二染色：未染色的顶点先染成 0；沿每条边把邻居染成相反颜色。若遇到一条边两端颜色相同，说明无法完成二染色，图不是二分图。",
                    "图可能有多个连通分量，因此每个尚未染色的顶点都要作为一次 BFS 的起点。孤立点可以任意染一种颜色，不会破坏二分图性质。",
                    "无向图是二分图，当且仅当它不含奇数长度的环。自环长度为 1，是奇环，因此自环会使图不是二分图。",
                ],
                "code": """#include <iostream>
#include <queue>
#include <vector>

bool is_bipartite(const std::vector<std::vector<int>>& graph) {
    int n = static_cast<int>(graph.size()) - 1;
    std::vector<int> color(n + 1, -1);
    for (int start = 1; start <= n; ++start) {
        if (color[start] != -1) continue;
        std::queue<int> q;
        q.push(start);
        color[start] = 0;
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int v : graph[u]) {
                if (color[v] == -1) {
                    color[v] = color[u] ^ 1;
                    q.push(v);
                } else if (color[v] == color[u]) {
                    return false;
                }
            }
        }
    }
    return true;
}

int main() {
    int n, m;
    std::cin >> n >> m;
    std::vector<std::vector<int>> graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        std::cin >> u >> v;
        graph[u].push_back(v);
        graph[v].push_back(u);
    }
    std::cout << (is_bipartite(graph) ? "YES" : "NO") << '\\n';
    return 0;
}""",
                "input": "4 4\n1 2\n2 3\n3 4\n4 1",
                "output": "YES",
            },
            {
                "heading": "五、强连通分量：有向图中的互相可达",
                "paragraphs": [
                    "有向图中，从 u 能沿有向边到达 v，不代表从 v 也能到达 u。若 u 能到达 v 且 v 能到达 u，就称两点互相可达。",
                    "强连通分量（SCC）是有向图中极大的互相可达顶点集合。一个分量内任意两点都能互相到达；不同 SCC 之间不可能双向互达。",
                    "无向图的连通分量与有向图的强连通分量不是同一个概念。把有向边忽略方向后得到的连通分量通常称为弱连通分量，不能替代 SCC。",
                ],
            },
            {
                "heading": "六、Kosaraju：两遍 DFS 求强连通分量",
                "paragraphs": [
                    "Kosaraju 算法先在原图上进行 DFS，结点完成递归后按完成时间顺序加入数组 order。完成时间较晚的结点会排在 order 的后面。",
                    "接着把所有有向边反向，得到反图。按 order 的逆序依次检查顶点：若尚未分配 SCC，就在反图上启动 DFS，本次访问到的顶点恰好构成一个新的强连通分量。",
                    "第一遍 DFS 的完成顺序帮助确定搜索顺序；第二遍在反图上限制搜索边界。两遍 DFS 都只遍历每个顶点和边常数次，总时间 O(V+E)，空间 O(V+E)。",
                    "实现时要确保第一遍在原图、第二遍在反图；order 必须按 DFS 完成时加入，而不是刚进入结点时加入。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <vector>

void dfs1(int u, const std::vector<std::vector<int>>& graph,
          std::vector<bool>& visited, std::vector<int>& order) {
    visited[u] = true;
    for (int v : graph[u]) {
        if (!visited[v]) dfs1(v, graph, visited, order);
    }
    order.push_back(u);
}

void dfs2(int u, const std::vector<std::vector<int>>& reverse_graph,
          std::vector<bool>& visited) {
    visited[u] = true;
    for (int v : reverse_graph[u]) {
        if (!visited[v]) dfs2(v, reverse_graph, visited);
    }
}

int main() {
    int n, m;
    std::cin >> n >> m;
    std::vector<std::vector<int>> graph(n + 1), reverse_graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        std::cin >> u >> v;
        graph[u].push_back(v);
        reverse_graph[v].push_back(u);
    }

    std::vector<bool> visited(n + 1, false);
    std::vector<int> order;
    for (int i = 1; i <= n; ++i) {
        if (!visited[i]) dfs1(i, graph, visited, order);
    }

    std::fill(visited.begin(), visited.end(), false);
    int components = 0;
    for (int i = n - 1; i >= 0; --i) {
        int u = order[i];
        if (!visited[u]) {
            ++components;
            dfs2(u, reverse_graph, visited);
        }
    }
    std::cout << components << '\\n';
    return 0;
}""",
                "input": "5 6\n1 2\n2 1\n2 3\n3 4\n4 3\n4 5",
                "output": "3",
            },
            {
                "heading": "七、三类问题的关系与选型",
                "paragraphs": [
                    "无向图连通分量回答“忽略方向时，哪些点属于同一块”；二分图回答“能否把顶点分成两侧，使每条边跨越两侧”；有向图 SCC 回答“哪些点之间存在双向可达关系”。",
                    "DFS/BFS 是遍历工具，不是某一种特定的连通性定义；并查集是集合合并工具，适合无向图加边场景；Kosaraju 是专门求有向图 SCC 的算法。",
                    "不要把“从起点能到达所有点”当成“图强连通”。强连通要求任意两点都互相可达。也不要在有向图中随意把边当作无向边。",
                ],
            },
            {
                "heading": "八、边界、复杂度与实现检查",
                "paragraphs": [
                    "使用邻接表时，图的存储空间为 O(V+E)。DFS、BFS、二染色和 Kosaraju 都是 O(V+E) 时间；并查集在路径压缩与按大小合并下具有近常数摊还操作复杂度。",
                    "测试时至少覆盖：空边图、多个孤立点、单个连通分量、多个分量、自环、偶环、奇环、单向边和多个 SCC。尤其要验证外层循环是否处理所有未访问顶点。",
                    "递归 DFS 可能在极长链上造成栈深度问题。若题目规模很大，应根据语言运行环境选择迭代 DFS、BFS，或使用经过验证的非递归 SCC 实现。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "只从顶点 1 启动一次 DFS 就认为找到了所有连通分量。",
                "why": "图可能不连通，其他分量和孤立点不会被访问。",
                "fix": "外层循环遍历全部顶点，每遇到未访问顶点就启动一次搜索。",
            },
            {
                "mistake": "把连通分量定义成任意一条路径或任意一个搜索树。",
                "why": "连通分量是极大连通顶点集合，不是 DFS 树的某个任意子集。",
                "fix": "一次从未访问顶点启动的完整 DFS/BFS 所到达的顶点构成一个分量。",
            },
            {
                "mistake": "在有向图中忽略边方向来计算强连通分量。",
                "why": "单向可达不等于互相可达，忽略方向只能得到弱连通关系。",
                "fix": "严格按有向边方向定义路径，并使用 SCC 算法。",
            },
            {
                "mistake": "二分图染色时只处理一个连通分量。",
                "why": "图可能有多个互不相连的部分。",
                "fix": "对所有未染色顶点分别启动 BFS 或 DFS。",
            },
            {
                "mistake": "认为没有三角形就一定是二分图。",
                "why": "长度为 5、7 等其他奇数的环同样会破坏二分图性质。",
                "fix": "使用二染色完整检查，或正确证明图中不存在任何奇环。",
            },
            {
                "mistake": "二分图检查没有处理自环。",
                "why": "自环连接顶点自身，要求同一顶点同时处于两种颜色。",
                "fix": "遇到自环时应判定为非二分图。",
            },
            {
                "mistake": "Kosaraju 第一遍 DFS 在进入结点时就记录 order。",
                "why": "算法需要的是 DFS 完成时间顺序。",
                "fix": "遍历完所有出边后再把当前结点 push_back 到 order。",
            },
            {
                "mistake": "Kosaraju 第二遍仍在原图上搜索。",
                "why": "第二遍必须沿反图边遍历，才能按完成顺序切分 SCC。",
                "fix": "单独构建 reverse_graph，第二遍 DFS 只访问反图。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-graph-connectivity-ex1",
                "level": "基础巩固",
                "prompt": "无向图有 5 个顶点，边为 (1,2)、(2,3)、(4,5)。图有多少个连通分量？",
                "input": "",
                "output": "2",
                "hint": "顶点 1、2、3 属于一块，顶点 4、5 属于另一块。",
            },
            {
                "id": "intermediate-graph-connectivity-ex2",
                "level": "综合应用",
                "prompt": "一个无向图包含长度为 5 的简单环。它是否为二分图？说明理由。",
                "input": "",
                "output": "不是。二分图不含奇数长度的环，长度为 5 的环无法二染色。",
                "hint": "沿环交替染色，最后一条边会连接到与起点相同颜色的顶点。",
            },
            {
                "id": "intermediate-graph-connectivity-ex3",
                "level": "迁移挑战",
                "prompt": "有向图中存在边 1→2、2→1、2→3。顶点 1、2、3 是否属于同一个强连通分量？",
                "input": "",
                "output": "不是。1 和 2 互相可达，但 3 无法到达 1 或 2，因此 {1,2} 与 {3} 属于不同 SCC。",
                "hint": "检查任意两点是否都能双向到达。",
            },
        ],
        "summary": [
            "无向图连通分量是极大连通顶点集合，DFS/BFS 外层循环必须覆盖所有顶点。",
            "邻接表 DFS/BFS 求连通分量的时间复杂度为 O(V+E)。",
            "并查集适合无向图只增加边的连通维护，普通并查集不支持删边拆分。",
            "无向图二分图可用 BFS/DFS 二染色判断，当且仅当不存在奇环。",
            "有向图强连通要求分量内任意两点互相可达，不能与弱连通混淆。",
            "Kosaraju 在原图完成顺序 DFS，再在反图按逆序 DFS，时间复杂度 O(V+E)。",
        ],
        "mastery_check": [
            "我能区分连通图、连通分量和孤立点。",
            "我能用 DFS 或 BFS 求出非连通图的所有分量。",
            "我能解释图遍历的 O(V+E) 复杂度来源。",
            "我能说明并查集适合加边但不能直接处理普通删边。",
            "我能用二染色判断二分图，并处理多个分量和自环。",
            "我能解释二分图与不存在奇环的等价关系。",
            "我能区分有向图的弱连通与强连通。",
            "我能描述 Kosaraju 两遍 DFS 的图、反图和完成顺序。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课把无向连通分量、二分图和有向图 SCC 分成三个不同问题讲授。课堂必须反复强调边方向、全图外层循环和 Kosaraju 的完成顺序。洛谷题目尚未逐题核验，保持空映射。",
    }
]
