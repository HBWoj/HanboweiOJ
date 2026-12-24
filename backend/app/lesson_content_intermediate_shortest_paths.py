"""Intermediate lesson: shortest paths with Dijkstra, Bellman-Ford, and SPFA."""

INTERMEDIATE_SHORTEST_PATHS_LESSONS = [
    {
        "id": "intermediate.graph.shortest_paths.lesson-01",
        "knowledge_point_id": "intermediate.graph.shortest_paths",
        "title": "最短路算法：Dijkstra、Bellman-Ford 与 SPFA",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 150,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [22],
            "knowledge": "最短路算法：认识 Bellman-Ford、Dijkstra 和 SPFA 等算法。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握图的邻接表、连通性、队列、优先队列和基本复杂度分析的提高级学习者",
        "prerequisites": [
            "理解有向图、无向图、边和边权，能用邻接表或边列表存图。",
            "掌握 BFS、队列、优先队列和基本图遍历。",
            "理解 long long、无穷大哨兵值和整数溢出风险。",
            "能解释 O(V+E)、O(E log V) 等常见复杂度。",
        ],
        "objectives": [
            "准确描述单源最短路径问题，并区分边权、路径长度和不可达状态。",
            "理解松弛操作：用已知更短的路径更新某个顶点的当前距离。",
            "能使用邻接表和小根堆实现非负边权图的 Dijkstra 算法。",
            "理解 Dijkstra 的贪心前提，说明负权边会破坏其正确性。",
            "能使用边列表实现 Bellman-Ford，并检测从源点可达的负权环。",
            "理解 SPFA 是 Bellman-Ford 的队列优化形式，而不是具有更好最坏复杂度的新算法。",
            "能根据边权是否非负、是否存在负权边、图规模和查询类型选择算法。",
            "能正确处理重边、零权边、不可达顶点、负权边和距离溢出等边界。",
        ],
        "core_idea": "最短路算法反复进行松弛：若 dist[u] 已知且 dist[u]+w(u,v) 更小，就更新 dist[v]。非负边权单源最短路优先使用 Dijkstra；允许负权边时使用 Bellman-Ford，或在理解其最坏复杂度后谨慎使用 SPFA。负权环若从源点可达，则最短距离没有有限下界。",
        "classroom_exercises": [
            "在带非负权的 5 个顶点小图上手工执行 Dijkstra，记录每次确定的顶点和距离数组。",
            "给出一条负权边但没有负权环的有向图，比较 Dijkstra 的前提与 Bellman-Ford 的松弛过程。",
            "构造一个从源点可达的负权环和一个不可达的负权环，说明单源算法应报告哪一种。",
        ],
        "previous_lesson_id": "intermediate.graph.connectivity.lesson-01",
        "next_lesson": "最小生成树：使用 Prim 或 Kruskal 连接所有顶点并使总边权最小。",
        "sections": [
            {
                "heading": "一、最短路问题：从起点出发，寻找最小路径长度",
                "paragraphs": [
                    "图中的每条边可以带有一个权值，表示距离、时间、费用或其他代价。路径长度定义为路径上所有边权之和。给定源点 s，求 s 到每个顶点 v 的最小路径长度，就是单源最短路径问题。",
                    "dist[v] 表示当前已知的从 s 到 v 的最短距离。它不是任何时候都已经是最终答案：算法需要通过不断发现更短的路线来更新它。若 v 当前不可达，就用一个足够大的数 INF 表示，而不是把它当作普通距离参与加法。",
                    "权值可以为零，也可能为负数。边权是否允许为负数，是选择最短路算法时最重要的条件之一。若存在从源点可达的负权环，就可以反复绕环降低路径总权值，因此不存在有限的最短距离。",
                    "本课重点是单源最短路。所有点对最短路是另一类问题，常见方法包括 Floyd-Warshall；不要把单源算法的适用范围误认为所有最短路问题的通用解法。",
                ],
            },
            {
                "heading": "二、核心操作：松弛（relaxation）",
                "paragraphs": [
                    "假设已经知道从源点到 u 的距离 dist[u]，并且图中有一条边 u→v，权值为 w。如果 dist[u]+w 小于当前 dist[v]，那么经过 u 到达 v 会更短，可以把 dist[v] 更新为 dist[u]+w。这一步叫作松弛。",
                    "更新前必须确认 dist[u] 不是 INF，否则 INF+w 可能溢出或产生没有意义的结果。实际实现中还要选择 long long 保存距离，并使用 LLONG_MAX/4 之类留有加法余量的 INF。",
                    "松弛是多种最短路算法共享的基本动作。Dijkstra 决定每次优先处理哪个当前距离最小的顶点；Bellman-Ford 按轮次扫描所有边；SPFA 则只把距离发生变化的顶点放入队列。",
                    "如果图是无权图，所有边都可以看作权值为 1，此时 BFS 就能在 O(V+E) 时间求单源最短距离。带权图不能不加判断地用普通 BFS 替代。",
                ],
                "code": """#include <iostream>
#include <vector>
#include <limits>

int main() {
    const long long INF = std::numeric_limits<long long>::max() / 4;
    std::vector<long long> dist = {0, INF, INF, INF};
    // 已知 1 到 2 的边权为 5，尝试松弛顶点 2。
    int u = 0;
    int v = 1;
    long long weight = 5;
    if (dist[u] != INF && dist[u] + weight < dist[v]) {
        dist[v] = dist[u] + weight;
    }
    std::cout << dist[v] << std::endl;
    return 0;
}""",
                "input": "",
                "output": "5",
            },
            {
                "heading": "三、Dijkstra：非负边权图的高效单源最短路",
                "paragraphs": [
                    "Dijkstra 适用于所有边权都非负的图。它维护尚未最终确定距离的顶点，每次取出当前 dist 最小的顶点 u，并尝试用 u 的出边松弛邻居。",
                    "为什么可以贪心地确定 u？因为边权非负。从源点到任何尚未处理顶点的其他路线，只要继续向前走，距离就不会变小；因此当前最小的 dist[u] 不可能再被一条经过其他未确定顶点的路线改得更短。",
                    "使用优先队列时，堆中可能存在同一个顶点的多个旧距离记录。若取出的 d 与 dist[u] 不相等，说明它已经过期，必须跳过。漏掉这句会做大量重复工作，复杂度可能明显变差。",
                    "常用邻接表和小根堆实现的时间复杂度为 O((V+E) log V)，通常写作 O(E log V)（连通且 E 不小于 V 时）。Dijkstra 不允许负权边；即使只有一条负权边，也不能保证结果正确。",
                ],
                "code": """#include <functional>
#include <iostream>
#include <limits>
#include <queue>
#include <utility>
#include <vector>

using Edge = std::pair<int, long long>;

int main() {
    int n, m, source;
    std::cin >> n >> m >> source;
    std::vector<std::vector<Edge>> graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        long long w;
        std::cin >> u >> v >> w;
        graph[u].push_back({v, w});
    }

    const long long INF = std::numeric_limits<long long>::max() / 4;
    std::vector<long long> dist(n + 1, INF);
    using State = std::pair<long long, int>;
    std::priority_queue<State, std::vector<State>, std::greater<State>> pq;

    dist[source] = 0;
    pq.push({0, source});
    while (!pq.empty()) {
        auto [current_dist, u] = pq.top();
        pq.pop();
        if (current_dist != dist[u]) continue;

        for (const auto& edge : graph[u]) {
            int v = edge.first;
            long long w = edge.second;
            if (current_dist + w < dist[v]) {
                dist[v] = current_dist + w;
                pq.push({dist[v], v});
            }
        }
    }

    for (int v = 1; v <= n; ++v) {
        if (dist[v] == INF) std::cout << "INF";
        else std::cout << dist[v];
        if (v < n) std::cout << ' ';
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "5 6 1\n1 2 2\n1 3 5\n2 3 1\n2 4 2\n3 4 1\n4 5 3",
                "output": "0 2 3 4 7",
            },
            {
                "heading": "四、Bellman-Ford：允许负权边，并检测可达负权环",
                "paragraphs": [
                    "Bellman-Ford 使用边列表保存所有边。每一轮按顺序扫描全部边，对每条边 u→v 尝试松弛。若最短路径存在且不包含负权环，那么一条最短简单路径最多经过 V-1 条边，因此最多进行 V-1 轮就能得到答案。",
                    "如果某一轮没有任何距离更新，可以提前结束，因为后续扫描也不会再产生更短距离。完成 V-1 轮后再扫描一次：如果仍有一条边可以松弛，说明存在从源点可达的负权环。",
                    "检测的是从 source 可达的负权环。若负权环所在连通区域与 source 不连通，它不会影响 source 到其他点的单源最短距离，因此不应报告为本次查询的可达负权环。",
                    "Bellman-Ford 的时间复杂度为 O(VE)，适合规模较小、确实需要处理负权边或检测负权环的场景。它比 Dijkstra 慢，但适用条件更宽。",
                ],
                "code": """#include <iostream>
#include <limits>
#include <vector>

struct Edge {
    int from;
    int to;
    long long weight;
};

int main() {
    int n, m, source;
    std::cin >> n >> m >> source;
    std::vector<Edge> edges(m);
    for (Edge& edge : edges) {
        std::cin >> edge.from >> edge.to >> edge.weight;
    }

    const long long INF = std::numeric_limits<long long>::max() / 4;
    std::vector<long long> dist(n + 1, INF);
    dist[source] = 0;

    for (int round = 1; round < n; ++round) {
        bool changed = false;
        for (const Edge& edge : edges) {
            if (dist[edge.from] == INF) continue;
            if (dist[edge.from] + edge.weight < dist[edge.to]) {
                dist[edge.to] = dist[edge.from] + edge.weight;
                changed = true;
            }
        }
        if (!changed) break;
    }

    bool has_reachable_negative_cycle = false;
    for (const Edge& edge : edges) {
        if (dist[edge.from] != INF &&
            dist[edge.from] + edge.weight < dist[edge.to]) {
            has_reachable_negative_cycle = true;
            break;
        }
    }

    if (has_reachable_negative_cycle) {
        std::cout << "NEGATIVE CYCLE" << std::endl;
        return 0;
    }
    for (int v = 1; v <= n; ++v) {
        if (dist[v] == INF) std::cout << "INF";
        else std::cout << dist[v];
        if (v < n) std::cout << ' ';
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "5 6 1\n1 2 4\n1 3 5\n2 3 -2\n3 4 3\n2 4 4\n4 5 1",
                "output": "0 4 2 5 6",
            },
            {
                "heading": "五、SPFA：只处理发生变化的顶点",
                "paragraphs": [
                    "SPFA 可以理解为 Bellman-Ford 的队列优化形式。某个顶点 u 的 dist[u] 变小后，只有 u 的出边可能因此产生新的松弛，所以把 u 放入队列；取出 u 时再检查它的所有出边。",
                    "队列中使用 in_queue 标记，避免同一个顶点同时被重复加入。顶点出队后将标记清除；如果之后距离再次变小，它可以重新入队。",
                    "SPFA 在不少实际数据上可能很快，但最坏时间复杂度仍为 O(VE)，存在使它退化得很慢的数据。不能把 SPFA 宣传成最坏复杂度优于 Bellman-Ford 的算法，也不能在大规模竞赛题中不分析数据就盲目选择它。",
                    "下面的实现用路径边数标记检测从源点可达的负权环：若一次不断改善的路径已经包含至少 V 条边，就说明其中出现了重复顶点并形成可继续降低距离的负权环。实际竞赛中应优先考虑题目规模、数据特点和更稳健的 Bellman-Ford 方案。",
                ],
                "code": """#include <iostream>
#include <limits>
#include <queue>
#include <vector>

struct Edge {
    int to;
    long long weight;
};

int main() {
    int n, m, source;
    std::cin >> n >> m >> source;
    std::vector<std::vector<Edge>> graph(n + 1);
    for (int i = 0; i < m; ++i) {
        int u, v;
        long long w;
        std::cin >> u >> v >> w;
        graph[u].push_back({v, w});
    }

    const long long INF = std::numeric_limits<long long>::max() / 4;
    std::vector<long long> dist(n + 1, INF);
    std::vector<int> path_edges(n + 1, 0);
    std::vector<bool> in_queue(n + 1, false);
    std::queue<int> q;

    dist[source] = 0;
    q.push(source);
    in_queue[source] = true;

    while (!q.empty()) {
        int u = q.front();
        q.pop();
        in_queue[u] = false;

        for (const Edge& edge : graph[u]) {
            int v = edge.to;
            if (dist[u] + edge.weight < dist[v]) {
                dist[v] = dist[u] + edge.weight;
                path_edges[v] = path_edges[u] + 1;
                if (path_edges[v] >= n) {
                    std::cout << "NEGATIVE CYCLE" << std::endl;
                    return 0;
                }
                if (!in_queue[v]) {
                    q.push(v);
                    in_queue[v] = true;
                }
            }
        }
    }

    for (int v = 1; v <= n; ++v) {
        if (dist[v] == INF) std::cout << "INF";
        else std::cout << dist[v];
        if (v < n) std::cout << ' ';
    }
    std::cout << std::endl;
    return 0;
}""",
                "input": "5 6 1\n1 2 4\n1 3 5\n2 3 -2\n3 4 3\n2 4 4\n4 5 1",
                "output": "0 4 2 5 6",
            },
            {
                "heading": "六、如何选择算法：先看边权，再看规模",
                "paragraphs": [
                    "无权图：若每条边代价相同，可用 BFS，时间 O(V+E)。非负权图：通常使用堆优化 Dijkstra，时间 O((V+E) log V)。",
                    "存在负权边但没有可达负权环，且规模允许 O(VE)：使用 Bellman-Ford。若题目明确适合队列优化、数据规模和构造特点也支持，可以考虑 SPFA，但要牢记它的最坏复杂度仍为 O(VE)。",
                    "若题目要求所有顶点对之间的最短距离，单源 Dijkstra/Bellman-Ford/SPFA 需要重复运行或换用其他算法；例如 Floyd-Warshall 的时间复杂度为 O(V^3)，适合顶点数较小的稠密图。",
                    "不要只看算法名字做选择。读题时先确认：图是有向还是无向、边权是否非负、是否可能有负权环、求单源还是多源、V 和 E 的上限是多少。",
                ],
            },
            {
                "heading": "七、路径还原：距离之外还要知道怎么走",
                "paragraphs": [
                    "如果题目不仅要求最短距离，还要求输出一条最短路径，可以在成功松弛 dist[v] 时记录 parent[v] = u。算法结束后，从终点沿 parent 不断回溯到 source，再将顶点序列反转。",
                    "只有当终点可达时才能回溯；不可达顶点的 parent 没有有效路径含义。若存在多条同长度最短路，parent 只保存其中一条，不代表路径唯一。",
                    "若要在 Dijkstra 中还原路径，只需在松弛成功时同步更新 parent。Bellman-Ford 也可以使用相同思路，但一旦检测到可达负权环，就不能把有限最短路径作为结果输出。",
                ],
            },
            {
                "heading": "八、实现检查与边界条件",
                "paragraphs": [
                    "距离数组必须初始化为 INF，只有 source 的距离为 0。每次从 INF 出发前都要先判断可达，避免 INF 加权值溢出。距离和边权使用 long long，且 INF 应留出足够的加法余量。",
                    "Dijkstra 的优先队列必须跳过过期状态，并且只能用于非负边权。Bellman-Ford 的负环检测必须忽略 dist[from] == INF 的边，否则会把不可达负权环误报成源点可达负权环。",
                    "有向图只存 u→v；无向图要把每条无向边加入两个方向。重边不需要特殊去重，松弛会自然保留更短结果；零权边是合法边，不应被误认为不存在。",
                    "递归不是本课算法的必要部分。对大规模图优先使用迭代队列或循环结构；同时按题目约束估算 O(V+E)、O(E log V) 和 O(VE) 是否能在时限内完成。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把 BFS 直接用于任意带权图。",
                "why": "普通 BFS 按边数层次扩展，不能保证先找到总代价最小的路径。",
                "fix": "只有所有边权相同（例如都为 1）时才直接使用普通 BFS；一般非负权图使用 Dijkstra。",
            },
            {
                "mistake": "在含负权边的图上直接使用 Dijkstra。",
                "why": "已经取出并确定的顶点，可能被之后经过负权边的路线进一步降低。",
                "fix": "出现负权边时改用 Bellman-Ford，或在明确理解其适用条件和最坏复杂度后考虑 SPFA。",
            },
            {
                "mistake": "优先队列弹出状态后不检查是否过期。",
                "why": "同一顶点可能有多个距离记录，旧记录会导致重复扫描出边。",
                "fix": "弹出 (d,u) 后先判断 d != dist[u]，不相等就 continue。",
            },
            {
                "mistake": "把 INF 当作普通数值直接加边权。",
                "why": "大数加法可能溢出，也可能制造虚假的可达距离。",
                "fix": "松弛前先判断 dist[u] != INF，并使用有余量的 long long 哨兵值。",
            },
            {
                "mistake": "Bellman-Ford 只扫描 V-1 轮，不做额外负环检测。",
                "why": "算法无法区分正常收敛和可达负权环导致的持续下降。",
                "fix": "V-1 轮后再扫描所有边；若仍可松弛且起点可达，则存在可达负权环。",
            },
            {
                "mistake": "把不可达区域中的负权环也报告为源点可达负权环。",
                "why": "该环不能影响源点到任何顶点的路径。",
                "fix": "负环检测时只检查 dist[edge.from] != INF 的边。",
            },
            {
                "mistake": "认为 SPFA 的最坏时间复杂度优于 Bellman-Ford。",
                "why": "SPFA 只是改变边松弛的调度方式，最坏情况下仍可能达到 O(VE)。",
                "fix": "根据数据规模和结构选择算法；没有可靠依据时优先使用复杂度更稳定的算法。",
            },
            {
                "mistake": "把有向边只加入反方向，或把无向边只加入一个方向。",
                "why": "存图方向与题目定义不一致会改变可达关系和最短距离。",
                "fix": "有向边只加入题目给出的方向；无向边分别加入 u→v 和 v→u。",
            },
            {
                "mistake": "用 int 保存可能很大的路径距离。",
                "why": "多条边权累加后可能超出 int 范围。",
                "fix": "距离、边权和 INF 使用 long long，并检查加法边界。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-shortest-paths-ex1",
                "level": "基础巩固",
                "prompt": "有向图有 4 个顶点，源点为 1，边为 1→2（权 0）、2→3（权 4）、1→3（权 9）。求从 1 到各点的最短距离。",
                "input": "",
                "output": "0 0 4 INF",
                "hint": "零权边仍然是一条有效边；顶点 4 不可达。",
            },
            {
                "id": "intermediate-shortest-paths-ex2",
                "level": "综合应用",
                "prompt": "有向图边为 1→2（权 3）、1→3（权 8）、2→3（权 -5）、3→4（权 2）。为什么不应使用 Dijkstra？请计算从 1 出发的最短距离。",
                "input": "",
                "output": "0 3 -2 0。存在负权边，Dijkstra 的贪心前提不成立；可用 Bellman-Ford。",
                "hint": "先走 1→2，再走负权边 2→3，最后走 3→4。",
            },
            {
                "id": "intermediate-shortest-paths-ex3",
                "level": "迁移挑战",
                "prompt": "说明为什么边 2→3（权 -2）、3→2（权 1）构成负权环；若源点 1 可以到达顶点 2，该单源最短路问题应如何报告？",
                "input": "",
                "output": "环总权值为 -1，可反复绕行使路径代价无限下降，因此不存在有限最短距离，应报告从源点可达负权环。",
                "hint": "把环上所有边权相加，并判断源点是否能到达环。",
            },
        ],
        "summary": [
            "最短路通过松弛更新距离；不可达顶点使用 INF 表示。",
            "Dijkstra 适用于非负边权，堆优化实现需要跳过过期状态，复杂度约为 O((V+E) log V)。",
            "Bellman-Ford 扫描全部边至多 V-1 轮，时间 O(VE)，并可检测源点可达负权环。",
            "SPFA 是 Bellman-Ford 的队列优化形式，实际可能较快，但最坏时间仍为 O(VE)。",
            "可达负权环使单源最短距离没有有限下界；不可达负权环不影响本次源点查询。",
            "实现时必须处理 long long、INF 加法、零权边、重边、方向和不可达顶点。",
        ],
        "mastery_check": [
            "我能解释 dist 数组、INF 和松弛操作的含义。",
            "我能说明普通 BFS 为什么不能直接解决任意带权最短路。",
            "我能说明 Dijkstra 为什么要求所有边权非负。",
            "我能写出堆优化 Dijkstra，并跳过过期优先队列状态。",
            "我能使用 Bellman-Ford 处理负权边并检测可达负权环。",
            "我能区分可达负权环与不可达负权环。",
            "我能说明 SPFA 的队列优化思想及其 O(VE) 最坏复杂度。",
            "我能根据边权、图规模和查询类型选择算法。",
            "我能处理不可达顶点、零权边、重边和 long long 距离。",
        ],
        "luogu_problems": [],
        "teacher_note": "课堂重点是算法适用条件而不是背诵模板。必须用反例说明 Dijkstra 不能处理负权边，并让学生亲自完成 Bellman-Ford 的逐轮松弛。SPFA 要明确讲清最坏 O(VE)，不能把经验表现说成复杂度保证。洛谷映射尚未逐题核验，保持空映射。",
    }
]
