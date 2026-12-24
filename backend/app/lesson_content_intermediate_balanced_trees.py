"""Intermediate lesson: balanced search trees, with a multiplicity-aware randomized Treap."""

INTERMEDIATE_BALANCED_TREE_LESSONS = [
    {
        "id": "intermediate.ds.balanced_trees.lesson-01",
        "knowledge_point_id": "intermediate.ds.balanced_trees",
        "title": "平衡树：让动态有序集合保持高效",
        "stage": "intermediate",
        "difficulty": 8,
        "duration_minutes": 120,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [21],
            "knowledge": "平衡树：认识 AVL、Treap、Splay 等动态平衡结构。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握二叉搜索树、递归、结构体和复杂度分析的提高级学习者",
        "prerequisites": [
            "理解二叉搜索树的左小右大性质和中序遍历。",
            "能使用递归维护二叉树，并理解树高与操作次数的关系。",
            "熟悉 vector、指针或结构体，以及动态内存的基本概念。",
            "理解集合、重复元素和第 k 小等有序统计问题。",
        ],
        "objectives": [
            "解释普通二叉搜索树在有序插入时可能退化为链表，导致操作达到 O(n)。",
            "理解平衡树通过局部调整控制树高，从而改善动态有序集合操作效率。",
            "区分 AVL 树的高度平衡约束、Treap 的搜索树与堆序双重性质，以及 Splay 的伸展思想。",
            "理解旋转只改变局部父子关系，不改变中序序列和二叉搜索树键值顺序。",
            "能实现支持重复键值的随机化 Treap，掌握插入、删除和查找。",
            "能维护子树大小，并实现第 k 小与严格小于 x 的元素个数查询。",
            "说明 Treap 操作复杂度是基于随机优先级的期望 O(log n)，而不是无条件的最坏 O(log n)。",
            "根据题目是否需要动态修改、重复值、排名和前驱后继等操作选择合适的数据结构。",
        ],
        "core_idea": "平衡树仍然遵循二叉搜索树的键值顺序，但会通过旋转或伸展等机制避免树长期过高。本课以 Treap 为可运行实现：键值满足二叉搜索树性质，随机优先级满足堆序性质，并维护子树大小以支持动态排名查询。",
        "classroom_exercises": [
            "依次插入 1、2、3、4、5，画出普通二叉搜索树可能形成的链，并数出查找 5 需要访问的结点数。",
            "观察一次左右旋转前后的中序遍历，说明为什么键值有序关系没有改变。",
            "在含重复键值的 Treap 中，手算每个结点的 cnt 与 size，并求第 4 小元素。",
        ],
        "previous_lesson_id": "intermediate.ds.trie.lesson-01",
        "next_lesson": "图的连通性：用 DFS、BFS 和并查集理解连通分量。",
        "sections": [
            {
                "heading": "一、普通二叉搜索树为什么会变慢",
                "paragraphs": [
                    "二叉搜索树（BST）满足左子树键值小于根、右子树键值大于根（本课先讨论互异键值）。查找、插入和删除沿着根到某个结点的路径进行，耗时与树高 h 成正比。",
                    "若插入顺序接近随机，树形通常不会太差；但若依次插入 1、2、3、4、5，普通 BST 可能形成只有右孩子的链。此时 h=n，查找和插入都可能达到 O(n)。",
                    "因此，动态有序集合不仅需要维护键值顺序，还需要控制树高。平衡树的核心不是改变 BST 的排序规则，而是在更新后调整结构。",
                ],
                "code": """#include <iostream>\n\nint main() {\n    const int n = 5;\n    int visits = 0;\n    for (int x = 1; x <= n; ++x) {\n        ++visits; // 在退化链中查找最右端元素需要逐个访问\n    }\n    std::cout << visits << '\\n';\n    return 0;\n}""",
                "input": "",
                "output": "5",
            },
            {
                "heading": "二、旋转：局部调整但保持中序顺序",
                "paragraphs": [
                    "旋转是平衡搜索树常用的局部结构调整。以左旋为例：设 x 有右孩子 y，旋转后 y 成为这段子树的新根，x 成为 y 的左孩子，y 原来的左子树转为 x 的右子树。",
                    "旋转前后，中序遍历仍然按相同的键值顺序输出。这是因为被移动的中间子树中的键值，仍然严格位于 x 与 y 之间。",
                    "旋转本身只改变常数个指针或下标关系，但它能改变子树高度。AVL、红黑树和 Treap 等结构会在各自规则下决定何时旋转。",
                ],
                "code": """#include <iostream>\n\nstruct Node { int key; Node* left; Node* right; };\n\nNode* rotate_left(Node* x) {\n    Node* y = x->right;\n    x->right = y->left;\n    y->left = x;\n    return y;\n}\n\nint main() {\n    Node a{1, nullptr, nullptr};\n    Node c{3, nullptr, nullptr};\n    Node b{2, &a, &c};\n    Node* root = rotate_left(&b);\n    std::cout << root->key << ' ' << root->left->key << '\\n';\n    return 0;\n}""",
                "input": "",
                "output": "3 2",
            },
            {
                "heading": "三、AVL、Treap 与 Splay 的平衡思想",
                "paragraphs": [
                    "AVL 树为每个结点维护左右子树高度差（平衡因子），要求其绝对值不超过 1。插入或删除后，若局部失衡，就通过单旋或双旋恢复条件。它对高度控制严格，查找性能稳定。",
                    "Treap 同时维护两种顺序：按键值满足 BST 性质，按随机优先级满足堆序性质。插入后通过旋转或等价的合并操作恢复堆序。随机优先级使树高在期望意义上为 O(log n)。",
                    "Splay 树在访问结点后将其伸展到根附近，不显式维护固定平衡因子。它的单次操作最坏可能很慢，但一系列操作具有摊还复杂度保证。",
                    "这些结构的证明和完整实现各有深度。本课重点实现 Treap，并要求学生理解 AVL 与 Splay 的约束和复杂度口径，不能把三者的性质混写。",
                ],
            },
            {
                "heading": "四、Treap 的两个不变量",
                "paragraphs": [
                    "Treap 名称来自 Tree 与 Heap。每个结点保存 key 和 priority：按 key 看，它是一棵二叉搜索树；按 priority 看，它是一棵堆。本课使用优先级越大越靠近根的大根堆约定。",
                    "若结点 x 的左子树所有键值小于 x->key，右子树所有键值大于 x->key，同时父结点优先级不小于孩子，就同时满足两种性质。",
                    "优先级由随机数生成器分配。随机化降低输入顺序对树形的影响，但复杂度是期望界；固定随机种子便于复现实验，不代表对抗性场景下有确定的最坏 O(log n) 保证。",
                ],
            },
            {
                "heading": "五、重复键值与子树大小",
                "paragraphs": [
                    "竞赛题常出现重复数值。若把相同键值分别插入不同结点，会增加实现和旋转时的边界复杂度。本课在一个结点中用 cnt 记录该键值出现次数。",
                    "size 表示整棵子树包含的元素总数，重复元素按出现次数计入：size(x)=size(left)+size(right)+cnt。每次修改孩子或 cnt 后，都要重新计算 size。",
                    "空指针对应的子树大小为 0。维护 size 的函数应在结构修改完成后调用，避免第 k 小或排名查询读取旧值。",
                ],
            },
            {
                "heading": "六、插入、删除与合并",
                "paragraphs": [
                    "插入 key 时按 BST 规则递归下降。遇到空位置就创建新结点；遇到相同 key 就增加 cnt；递归返回后更新 size。若孩子优先级高于当前结点，通过旋转让高优先级结点上升，恢复堆序。",
                    "删除一个 key 时，若 cnt 大于 1，只减少一次出现次数；否则把该结点的左右子树合并为一棵 Treap，再释放原结点。merge(a,b) 的前提是 a 中所有键值小于 b 中所有键值。",
                    "删除前应确认 key 是否存在。merge 每次选择优先级较高的根，并递归合并其一侧子树；返回后更新 size。不要忘记释放被删除结点，避免动态内存泄漏。",
                ],
            },
            {
                "heading": "七、第 k 小与排名查询",
                "paragraphs": [
                    "查询第 k 小（k 从 1 开始）时，先看左子树大小 L。若 k<=L，答案在左子树；若 L<k<=L+cnt，答案就是当前 key；否则进入右子树，并把 k 改为 k-L-cnt。",
                    "查询严格小于 x 的元素个数时，若 x<=当前 key，就去左子树；否则左子树和当前结点的 cnt 都小于 x，可以累加 size(left)+cnt，再进入右子树。",
                    "这两类查询都只沿一条根到叶子的路径进行，期望 O(log n)。k 不在 [1,size(root)] 时，第 k 小不存在，程序应明确处理，而不能访问空指针。",
                ],
            },
            {
                "heading": "八、综合程序：支持插入、删除、排名和第 k 小",
                "paragraphs": [
                    "下面的完整程序使用操作 1 x 插入一个 x，操作 2 x 删除一个 x（若存在），操作 3 x 查询严格小于 x 的元素个数，操作 4 k 查询第 k 小；不存在时输出 INVALID。",
                    "输入保证操作类型为 1 至 4，所有键值为 32 位有符号整数，k 使用整数。程序用固定种子初始化 mt19937，方便样例复现。实际竞赛中可根据环境和题目要求选择随机种子策略。",
                    "设当前元素总数为 n，Treap 的树高期望为 O(log n)，则插入、删除、排名和第 k 小均为期望 O(log n)，空间为 O(n)。极端随机优先级仍可能形成较高树，因此不能把期望复杂度说成严格最坏复杂度。",
                ],
                "code": """#include <cstdint>\n#include <iostream>\n#include <random>\n\nstruct Node {\n    int key;\n    std::uint32_t priority;\n    int count;\n    int size;\n    Node* left;\n    Node* right;\n    Node(int k, std::uint32_t p)\n        : key(k), priority(p), count(1), size(1), left(nullptr), right(nullptr) {}\n};\n\nint node_size(Node* t) { return t == nullptr ? 0 : t->size; }\n\nvoid pull(Node* t) {\n    if (t != nullptr) t->size = node_size(t->left) + node_size(t->right) + t->count;\n}\n\nNode* merge(Node* a, Node* b) {\n    if (a == nullptr) return b;\n    if (b == nullptr) return a;\n    if (a->priority > b->priority) {\n        a->right = merge(a->right, b);\n        pull(a);\n        return a;\n    }\n    b->left = merge(a, b->left);\n    pull(b);\n    return b;\n}\n\nvoid rotate_left(Node*& t) {\n    Node* p = t->right;\n    t->right = p->left;\n    p->left = t;\n    pull(t);\n    pull(p);\n    t = p;\n}\n\nvoid rotate_right(Node*& t) {\n    Node* p = t->left;\n    t->left = p->right;\n    p->right = t;\n    pull(t);\n    pull(p);\n    t = p;\n}\n\nvoid insert(Node*& t, int key, std::mt19937& rng) {\n    if (t == nullptr) {\n        t = new Node(key, rng());\n        return;\n    }\n    if (key == t->key) {\n        ++t->count;\n    } else if (key < t->key) {\n        insert(t->left, key, rng);\n        if (t->left->priority > t->priority) rotate_right(t);\n    } else {\n        insert(t->right, key, rng);\n        if (t->right->priority > t->priority) rotate_left(t);\n    }\n    pull(t);\n}\n\nbool contains(Node* t, int key) {\n    while (t != nullptr && t->key != key) t = key < t->key ? t->left : t->right;\n    return t != nullptr;\n}\n\nvoid erase_one(Node*& t, int key) {\n    if (t == nullptr) return;\n    if (key < t->key) {\n        erase_one(t->left, key);\n    } else if (key > t->key) {\n        erase_one(t->right, key);\n    } else if (t->count > 1) {\n        --t->count;\n    } else {\n        Node* old = t;\n        t = merge(t->left, t->right);\n        delete old;\n        return;\n    }\n    pull(t);\n}\n\nint count_less(Node* t, int key) {\n    int answer = 0;\n    while (t != nullptr) {\n        if (key <= t->key) {\n            t = t->left;\n        } else {\n            answer += node_size(t->left) + t->count;\n            t = t->right;\n        }\n    }\n    return answer;\n}\n\nbool kth(Node* t, int k, int& answer) {\n    if (k < 1 || k > node_size(t)) return false;\n    while (t != nullptr) {\n        int left_size = node_size(t->left);\n        if (k <= left_size) {\n            t = t->left;\n        } else if (k <= left_size + t->count) {\n            answer = t->key;\n            return true;\n        } else {\n            k -= left_size + t->count;\n            t = t->right;\n        }\n    }\n    return false;\n}\n\nvoid destroy(Node* t) {\n    if (t == nullptr) return;\n    destroy(t->left);\n    destroy(t->right);\n    delete t;\n}\n\nint main() {\n    std::mt19937 rng(20261224);\n    Node* root = nullptr;\n    int q;\n    std::cin >> q;\n    while (q--) {\n        int op, x;\n        std::cin >> op >> x;\n        if (op == 1) {\n            insert(root, x, rng);\n        } else if (op == 2) {\n            if (contains(root, x)) erase_one(root, x);\n        } else if (op == 3) {\n            std::cout << count_less(root, x) << '\\n';\n        } else if (op == 4) {\n            int answer = 0;\n            if (kth(root, x, answer)) std::cout << answer << '\\n';\n            else std::cout << \"INVALID\\n\";\n        }\n    }\n    destroy(root);\n    return 0;\n}""",
                "input": "10\n1 5\n1 2\n1 5\n1 8\n3 5\n4 3\n2 5\n4 2\n3 8\n4 3",
                "output": "1\n5\n5\n2\n8",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "认为普通 BST 的操作总是 O(log n)。",
                "why": "树可能因插入顺序而退化成链，高度达到 O(n)。",
                "fix": "分析操作复杂度时先写 O(h)，再说明平衡条件或随机化如何控制期望高度。",
            },
            {
                "mistake": "旋转后只修改指针，没有更新子树大小。",
                "why": "排名和第 k 小会继续使用过期的 size。",
                "fix": "先更新下降的旧根，再更新上升的新根；其他结构修改后也要自底向上 pull。",
            },
            {
                "mistake": "把 Treap 的随机期望复杂度说成最坏 O(log n)。",
                "why": "随机优先级仍可能产生较差树形。",
                "fix": "明确区分期望界、摊还界和最坏界。",
            },
            {
                "mistake": "重复键值没有统一处理。",
                "why": "同值结点会让删除、排名和旋转边界更复杂。",
                "fix": "本实现把重复次数放在 count 中，并让 size 按出现次数统计。",
            },
            {
                "mistake": "删除结点后忘记释放内存，或释放后继续访问旧指针。",
                "why": "可能造成内存泄漏或悬空指针访问。",
                "fix": "先保存旧结点，完成子树合并后释放旧结点，不再使用它。",
            },
            {
                "mistake": "merge 时不满足两棵树键值范围有序的前提。",
                "why": "合并结果可能破坏 BST 性质。",
                "fix": "只在左树所有键值小于右树所有键值时调用本课 merge。",
            },
            {
                "mistake": "第 k 小使用从 0 开始的 k，或忽略重复元素。",
                "why": "本课定义 k 从 1 开始，重复值占据多个排名位置。",
                "fix": "明确排名口径，并用 left_size 与 count 一起判断。",
            },
            {
                "mistake": "认为 AVL、Treap 和 Splay 的平衡规则相同。",
                "why": "它们维护的约束和复杂度证明不同。",
                "fix": "分别记住 AVL 高度差、Treap 双重序、Splay 伸展与摊还分析。",
            },
        ],

        "exercises": [
            {
                "id": "intermediate-balanced-tree-ex1",
                "level": "基础巩固",
                "prompt": "依次把 1、2、3、4 插入普通二叉搜索树，最坏情况下树高（按结点数计）是多少？为什么这会影响查找？",
                "input": "",
                "output": "树高为 4；查找可能需要沿链访问全部 4 个结点，时间为 O(n)。",
                "hint": "按插入顺序画出每个结点的右孩子。",
            },
            {
                "id": "intermediate-balanced-tree-ex2",
                "level": "综合应用",
                "prompt": "有序多重集合依次插入 2、5、5、8。严格小于 5 的元素个数是多少，第 3 小的元素是多少？",
                "input": "",
                "output": "严格小于 5 的元素有 1 个；第 3 小的元素是 5。",
                "hint": "重复元素分别占据排名位置。",
            },
            {
                "id": "intermediate-balanced-tree-ex3",
                "level": "迁移挑战",
                "prompt": "某题只需要静态数组排序后回答第 k 小，不发生插入和删除。是否一定需要平衡树？说明理由。",
                "input": "",
                "output": "不一定。静态数据可排序后按下标回答第 k 小；平衡树主要适合需要动态修改的有序集合。",
                "hint": "先判断数据是否会变化，再选择结构。",
            },
        ],
        "summary": [
            "普通 BST 操作耗时与树高相关，可能退化为 O(n)。",
            "旋转改变局部结构但保持中序键值顺序。",
            "AVL 通过高度差约束平衡；Treap 结合 BST 键值序与随机优先级堆序；Splay 通过伸展提供摊还保证。",
            "Treap 用随机优先级控制期望树高，操作是期望 O(log n)，不是严格最坏 O(log n)。",
            "重复键值可用 count 维护；子树 size 必须按出现次数统计并及时更新。",
            "维护 size 后可在期望 O(log n) 时间实现严格小于 x 的个数和第 k 小。",
        ],
        "mastery_check": [
            "我能说明普通 BST 为什么会因输入顺序退化。",
            "我能解释旋转为什么不破坏中序键值顺序。",
            "我能区分 AVL、Treap 和 Splay 的平衡思想。",
            "我能说出 Treap 的 BST 性质与堆序性质。",
            "我能处理重复键值并维护 count 与 size。",
            "我能实现或读懂 Treap 的插入、删除和合并。",
            "我能用子树大小查询第 k 小和严格小于 x 的元素个数。",
            "我能准确区分期望复杂度、摊还复杂度和最坏复杂度。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课用 Treap 建立平衡树的可执行模型；AVL 与 Splay 侧重性质比较，不假装在一课内完成三种结构的全部实现。授课时必须强调随机化期望复杂度，不应把它表述成最坏 O(log n)。尚未逐题核验洛谷题目，故不填入题号。",
    }
]
