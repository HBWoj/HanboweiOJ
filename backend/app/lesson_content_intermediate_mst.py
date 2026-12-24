"""Intermediate lesson: minimum spanning trees with Kruskal and Prim."""

INTERMEDIATE_MST_LESSONS = [
    {
        "id": "intermediate.graph.mst.lesson-01",
        "knowledge_point_id": "intermediate.graph.mst",
        "title": "最小生成树：Kruskal 与 Prim 算法",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 150,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [22],
            "knowledge": "最小生成树：使用 Prim 或 Kruskal 构造最小生成树。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握图的连通性、并查集、优先队列和基本贪心思想的提高级学习者",
        "prerequisites": [
            "理解无向带权图、连通分量和生成树。",
            "掌握并查集的 find、unite、路径压缩和按秩或按大小合并。",
            "掌握优先队列、小根堆和邻接表。",
            "能分析 O(E log E) 与 O(E log V) 等复杂度。",
        ],
        "objectives": [
            "准确理解生成树、最小生成树和最小生成森林的定义。",
            "说明含 n 个顶点的树恰有 n-1 条边，并且连通且无环。",
            "能使用 Kruskal 按边权从小到大选边，并用并查集避免成环。",
            "能使用 Prim 从一个起点逐步扩展当前生成树，并用小根堆选择最小跨界边。",
            "解释 Kruskal 与 Prim 的贪心选择思想，以及它们对负权边和相同权值的处理。",
            "区分连通图的最小生成树与非连通图的最小生成森林。",
            "根据顶点数、边数和图的存储方式选择 Prim 或 Kruskal。",
            "正确处理重边、自环、负权边、多个最优解和孤立顶点。",
        ],
        "core_idea": "最小生成树是在连通无向带权图中，选择 n-1 条边连接所有顶点且总权值最小的树。Kruskal 将边按权值排序，用并查集选择不会成环的边；Prim 从一个顶点开始，每次选择连接已选集合与未选顶点的最小边。两者都允许负权边；若图不连通，则不存在覆盖所有顶点的生成树，只能得到最小生成森林。",
        "classroom_exercises": [
            "给出一个 4 个顶点的带权无向图，手工按边权排序执行 Kruskal，并在每次选择时判断是否成环。",
            "从不同起点手工执行 Prim，观察得到的最小总权值相同，但选择边的顺序可能不同。",
            "给出一个不连通图，说明为什么无法构造覆盖全部顶点的生成树，以及并查集最终的分量数代表什么。",
        ],
        "previous_lesson_id": "intermediate.graph.shortest_paths.lesson-01",
        "next_lesson": "图论综合应用：在连通性、最短路和生成树之间识别题目模型。",
        "sections": [
            {
                "heading": "一、生成树：用最少的边连接所有顶点",
                "paragraphs": [
                    "给定一个无向图，如果选出其中一部分边，使所有顶点仍然连通，并且没有环，这些边构成一棵生成树。生成树包含原图的全部顶点，但不一定包含原图的全部边。",
                    "一棵含 n 个顶点的树恰好有 n-1 条边。反过来，对一个含 n 个顶点的无向图，如果选出的 n-1 条边能够让所有顶点连通，那么它们就不可能再含有环，因此构成一棵树。",
                    "如果每条边还有权值，生成树的权值就是所选边权之和。总权值最小的生成树称为最小生成树（Minimum Spanning Tree，MST）。",
                    "MST 的前提是原图连通。若原图不连通，就不存在覆盖全部顶点的生成树；对每个连通分量分别构造最小生成树，得到的是最小生成森林。",
                ],
            },
            {
                "heading": "二、贪心依据：每一步都安全地选择一条边",
                "paragraphs": [
                    "Kruskal 和 Prim 都使用贪心策略，但维护的对象不同。Kruskal 从全图的边中选择；Prim 维护一个已经接入生成树的顶点集合，并寻找它通向外部的最小边。",
                    "割（cut）可以把顶点划分为两个不相交的集合。连接两侧的边称为跨割边。对一个没有被之前选择破坏条件的割，跨割边中权值最小的边可以安全地加入某棵最小生成树。这是理解 Prim 和 Kruskal 贪心正确性的核心性质。",
                    "环性质也能帮助理解 Kruskal：如果某条边是一个环中权值严格最大的边，那么它不可能是唯一最优生成树必须选择的边。实际实现中不需要显式枚举环，使用并查集就能判断加入一条边是否会形成环。",
                    "边权可以为负数或零。MST 的目标是最小化所选边权总和，而不是要求边权非负；因此不要把最短路 Dijkstra 的非负权限制错误地套用到最小生成树。",
                ],
            },
            {
                "heading": "三、Kruskal：排序边，再用并查集避免成环",
                "paragraphs": [
                    "Kruskal 首先把所有边按权值从小到大排序。随后依次检查每条边 (u,v)：如果 find(u) 与 find(v) 不同，说明两个端点目前属于不同连通块，加入这条边不会形成环；合并两个集合，并把边权加入答案。",
                    "如果 find(u) 与 find(v) 相同，说明两个端点已经通过已选边连通，再加入这条边就会形成环，因此必须跳过。",
                    "当已经选择 n-1 条边时，生成树完成，可以提前结束。如果扫描完所有边仍不足 n-1 条，原图不连通，应报告不存在覆盖全部顶点的生成树。",
                    "排序复杂度为 O(E log E)，并查集操作的均摊复杂度接近 O(1)，因此总复杂度由排序主导，通常写作 O(E log E)。",
                ],
                "code": """#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>

struct Edge {
    int u;
    int v;
    long long weight;
};

struct DSU {
    std::vector<int> parent;
    std::vector<int> size;

    explicit DSU(int n) : parent(n + 1), size(n + 1, 1) {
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
        return true;
    }
};

int main() {
    int n, m;
    std::cin >> n >> m;
    std::vector<Edge> edges(m);
    for (Edge& edge : edges) {
        std::cin >> edge.u >> edge.v >> edge.weight;
    }

    std::sort(edges.begin(), edges.end(),
              [](const Edge& a, const Edge& b) {
                  return a.weight < b.weight;
              });

    DSU dsu(n);
    long long total_weight = 0;
    int chosen_edges = 0;
    for (const Edge& edge : edges) {
        if (dsu.unite(edge.u, edge.v)) {
            total_weight += edge.weight;
            ++chosen_edges;
            if (chosen_edges == n - 1) break;
        }
    }

    if (chosen_edges != n - 1) {
        std::cout << "DISCONNECTED" << std::endl;
    } else {
        std::cout << total_weight << std::endl;
    }
    return 0;
}""",
                "input": "5 7\n1 2 2\n1 3 3\n2 3 1\n2 4 4\n3 4 5\n3 5 6\n4 5 7",
                "output": "13",
            },
            {
                "heading": "四、Prim：从一个顶点逐步扩展生成树",
                "paragraphs": [
                    "Prim 从任意一个顶点开始，把它加入当前生成树。每一步在所有连接“已选顶点”和“未选顶点”的边中，选择权值最小的一条，把新的顶点接入生成树。",
                    "使用小根堆可以高效地维护候选边。堆中可能保存同一顶点的多条候选记录，因此弹出顶点后要先检查它是否已经 visited；已经加入生成树的顶点应直接跳过。",
                    "Prim 的邻接表实现适合稠密或稀疏图。使用堆的常见复杂度为 O(E log V)；若使用邻接矩阵并在线性扫描中寻找最小边，则可得到 O(V^2) 实现，适合稠密图。",
                    "Prim 同样允许负权边。若从起点 1 只能访问到原图的一部分顶点，说明原图不连通，不能把已访问部分误报成覆盖全图的最小生成树。",
                ],
                "code": """#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>

int main() {
    int n, m;
    std::cin >> n >> m;
    std::vector<std::vector<std::pair<int, long long>>> graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        long long w;
        std::cin >> u >> v >> w;
        graph[u].push_back({v, w});
        graph[v].push_back({u, w});
    }

    using State = std::tuple<long long, int>;
    std::priority_queue<State, std::vector<State>, std::greater<State>> pq;
    std::vector<bool> visited(n + 1, false);
    pq.push({0, 1});

    long long total_weight = 0;
    int visited_count = 0;
    while (!pq.empty()) {
        auto [weight, u] = pq.top();
        pq.pop();
        if (visited[u]) continue;

        visited[u] = true;
        ++visited_count;
        total_weight += weight;
        for (const auto& edge : graph[u]) {
            int v = edge.first;
            long long w = edge.second;
            if (!visited[v]) pq.push({w, v});
        }
    }

    if (visited_count != n) {
        std::cout << "DISCONNECTED" << std::endl;
    } else {
        std::cout << total_weight << std::endl;
    }
    return 0;
}""",
                "input": "5 7\n1 2 2\n1 3 3\n2 3 1\n2 4 4\n3 4 5\n3 5 6\n4 5 7",
                "output": "13",
            },
            {
                "heading": "五、Kruskal 与 Prim：如何选择",
                "paragraphs": [
                    "Kruskal 以边为中心：需要把边排序，并借助并查集判断是否成环。它特别适合边数相对较少的稀疏图，也适合题目已经给出边列表的情况。",
                    "Prim 以顶点集合为中心：从一个顶点开始扩展，常用邻接表和小根堆。对于稠密图，邻接矩阵加 O(V^2) 的 Prim 也很常见。",
                    "两种算法得到的最小生成树可能包含不同的边，尤其是图中存在相同权值的边时；但它们的最小总权值相同。最小生成树不一定唯一。",
                    "如果题目只问最小总权值，通常不必输出具体边集。如果要求输出边集，还需要记录每次成功加入的边，并按题目要求输出。",
                ],
            },
            {
                "heading": "六、不连通图、重边、自环与负权边",
                "paragraphs": [
                    "不连通图没有覆盖所有顶点的生成树。Kruskal 扫描完边后，若成功选择的边数小于 n-1，说明仍有多个连通块；Prim 从一个起点开始后，若访问顶点数小于 n，也说明图不连通。",
                    "自环 (u,u) 一定会被 Kruskal 的并查集判断为同一集合而跳过；Prim 也会因为 u 已访问而忽略它。重边可以保留，算法会自然比较它们的权值。",
                    "负权边在 MST 中完全合法。由于生成树必须连接所有顶点，加入一条负权边可能让总权值进一步降低；Prim 和 Kruskal 都不依赖边权非负这一条件。",
                    "n=1 时，只有一个顶点的图已经连通，最小生成树不需要边，总权值为 0。实现时要注意 n-1 为 0，不能错误地报告不连通。",
                ],
            },
            {
                "heading": "七、正确性与复杂度复盘",
                "paragraphs": [
                    "Kruskal 每次选择连接两个不同连通块的最小可用边，因此不会形成环；不断合并连通块，直到所有顶点连成一个集合。若图连通，最终恰好选出 n-1 条边。",
                    "Prim 每次选择连接当前树与外部顶点的最小跨割边。由割性质，这条边可以安全地加入某棵最小生成树；重复扩展直到所有顶点加入，得到最小生成树。",
                    "Kruskal 的主要成本是排序，复杂度 O(E log E)；Prim 的邻接表加堆实现通常为 O(E log V)，邻接矩阵实现为 O(V^2)。两者都需要 O(V+E) 或相应存图空间。",
                    "不要把最小生成树与最短路径树混淆。MST 最小化的是所有选中边的总权值；最短路径树关注的是源点到每个顶点的路径距离。两者的目标函数不同。",
                ],
            },
            {
                "heading": "八、实现检查与常见边界",
                "paragraphs": [
                    "Kruskal 必须先排序边，再用并查集判环；Prim 必须在无向图中把每条边加入两个方向，并在弹出堆状态时跳过已访问顶点。",
                    "总权值可能超过 int 范围，使用 long long。边权可以为负数；不要把负权边过滤掉。比较边权时不需要相减，避免比较器溢出。",
                    "MST 必须包含全部顶点。Kruskal 检查 chosen_edges == n-1；Prim 检查 visited_count == n。只算出一个连通分量的树，不代表整个图的 MST。",
                    "若图有多个最小生成树，不应要求算法输出固定的一组边；只要选边合法且总权值最小，就是正确答案。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把最小生成树理解成从某个起点出发的最短路径树。",
                "why": "MST 最小化所有选中边的总权值；最短路径树最小化源点到各点的路径距离，两者目标不同。",
                "fix": "先识别题目问的是连接全部顶点的最小总成本，还是从源点到各点的最短距离。",
            },
            {
                "mistake": "Kruskal 选边时不检查是否成环。",
                "why": "选出的边可能形成环，导致边数超过树所需的 n-1 条。",
                "fix": "每次选边前用并查集判断两个端点是否属于不同集合。",
            },
            {
                "mistake": "Kruskal 只排序边，却忘记合并两个集合。",
                "why": "并查集状态不更新，后续边会重复连接已经连通的顶点。",
                "fix": "成功选边后立即 unite(u,v)，并增加已选边数。",
            },
            {
                "mistake": "Prim 把无向边只存了一个方向。",
                "why": "Prim 需要从当前树内顶点访问树外邻居，单向存边会漏掉合法连接。",
                "fix": "对无向边分别加入 graph[u] 和 graph[v]。",
            },
            {
                "mistake": "Prim 弹出堆元素后不检查 visited。",
                "why": "一个顶点可能由多条候选边多次入堆，旧记录会重复计入答案。",
                "fix": "弹出后若 visited[u] 为 true，立即跳过；只有首次加入时累加边权。",
            },
            {
                "mistake": "认为 MST 不能使用负权边。",
                "why": "MST 只要求选 n-1 条边连接所有顶点并使总权值最小，不要求边权非负。",
                "fix": "保留负权边，照常按权值排序或放入小根堆。",
            },
            {
                "mistake": "不检查原图是否连通。",
                "why": "不连通图不存在覆盖全部顶点的生成树。",
                "fix": "Kruskal 检查选边数是否为 n-1；Prim 检查访问顶点数是否为 n。",
            },
            {
                "mistake": "用 int 保存 MST 总权值。",
                "why": "多条边权相加可能超出 int 的范围。",
                "fix": "边权和总权值都使用 long long。",
            },
            {
                "mistake": "认为最小生成树一定唯一。",
                "why": "若存在相同权值的替代边，可能有多种不同边集具有相同最小总权值。",
                "fix": "判断答案时优先比较总权值和树的合法性，不要强求某个固定边集。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-mst-ex1",
                "level": "基础巩固",
                "prompt": "一个连通无向图有 4 个顶点，边为 (1,2,1)、(2,3,2)、(3,4,3)、(1,4,10)。求最小生成树总权值。",
                "input": "",
                "output": "6",
                "hint": "选择权值为 1、2、3 的三条边即可连接全部四个顶点。",
            },
            {
                "id": "intermediate-mst-ex2",
                "level": "综合应用",
                "prompt": "一个连通无向图有边 (1,2,-3)、(2,3,2)、(1,3,4)。最小生成树总权值是多少？负权边能否选择？",
                "input": "",
                "output": "-1。选择权值 -3 和 2 的两条边；MST 允许负权边。",
                "hint": "生成树需要两条边连接三个顶点，选择总权值最小且不成环的边。",
            },
            {
                "id": "intermediate-mst-ex3",
                "level": "迁移挑战",
                "prompt": "一个无向图有 5 个顶点，边只有 (1,2,1)、(3,4,2)。是否存在覆盖全部顶点的最小生成树？",
                "input": "",
                "output": "不存在。图有多个连通分量，顶点 5 还是孤立点；只能分别构造最小生成森林。",
                "hint": "生成树必须让全部顶点连通，边数也必须是 n-1。",
            },
        ],
        "summary": [
            "生成树连接原图全部顶点且无环；含 n 个顶点的树恰好有 n-1 条边。",
            "MST 是连通无向带权图中总边权最小的生成树，允许零权和负权边。",
            "Kruskal 按边权排序，用并查集选择连接不同连通块的边，复杂度 O(E log E)。",
            "Prim 从一个顶点开始扩展，堆优化邻接表实现通常为 O(E log V)。",
            "不连通图不存在覆盖所有顶点的生成树，只能得到最小生成森林。",
            "MST 与最短路径树目标不同；最小生成树也不一定唯一。",
        ],
        "mastery_check": [
            "我能准确说出生成树必须满足的两个条件：连通和无环。",
            "我能说明含 n 个顶点的树为什么恰有 n-1 条边。",
            "我能手工执行 Kruskal，并用并查集判断选边是否成环。",
            "我能写出带路径压缩和按大小合并的并查集。",
            "我能写出 Prim 的小根堆版本，并跳过已经访问的顶点。",
            "我能解释 Prim 与 Kruskal 的贪心选择依据。",
            "我能说明负权边、零权边和重边可以出现在 MST 中。",
            "我能判断图不连通时为什么不存在覆盖全图的生成树。",
            "我能区分最小生成树与最短路径树。",
        ],
        "luogu_problems": [],
        "teacher_note": "建议先让学生手工执行 Kruskal，明确并查集如何阻止成环，再讲 Prim 的割性质。务必用负权边和不连通图做反例，避免学生把 MST 与 Dijkstra 混淆。洛谷映射尚未逐题核验，保持空映射。",
    }
]
