"""Beginner lesson on binary tree traversals."""

TREE_TRAVERSAL_LESSONS = [
    {
        "id": "beginner.ds.tree_traversal.lesson-01",
        "knowledge_point_id": "beginner.ds.tree_traversal",
        "title": "二叉树遍历：前序、中序和后序",
        "stage": "beginner",
        "difficulty": 4,
        "duration_minutes": 60,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [12],
            "knowledge": "掌握前序、中序和后序遍历。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解二叉树结点、左孩子和右孩子。",
            "会使用指针表示树结点。",
            "理解递归函数的出口和调用过程。",
        ],
        "objectives": [
            "理解树遍历是按照某种规则访问树中结点。",
            "能说出前序遍历的访问顺序：根、左、右。",
            "能说出中序遍历的访问顺序：左、根、右。",
            "能说出后序遍历的访问顺序：左、右、根。",
            "能使用递归函数实现三种深度优先遍历。",
            "能根据给定二叉树手动写出三种遍历序列。",
            "理解空结点是递归遍历的结束条件。",
        ],
        "core_idea": "二叉树遍历就是按照确定的规则访问每个结点。前序、中序和后序的区别在于访问根结点的时机，左右子树的递归处理方式相同。",
        "classroom_exercises": [
            "给出根结点为 1、左孩子为 2、右孩子为 3 的二叉树，分别写出三种遍历序列。",
            "给出一棵有 5 个结点的小树，沿着递归调用顺序标出每个结点何时输出。",
        ],
        "next_lesson": "常见特殊树：认识完全二叉树、堆、哈夫曼树和二叉搜索树。",
        "sections": [
            {
                "heading": "一、什么是遍历",
                "paragraphs": [
                    "遍历就是按照某种规则，把树中的结点逐个访问一次。访问可以是输出结点值，也可以是统计、修改或处理结点数据。",
                    "二叉树有根、左子树和右子树三个部分。三种常见深度优先遍历都要处理这三个部分，只是处理根结点的时机不同。",
                    "遍历时遇到空结点 nullptr 就停止当前递归分支，这是递归函数的重要出口。",
                ],
            },
            {
                "heading": "二、前序遍历：根、左、右",
                "paragraphs": [
                    "前序遍历的顺序是先访问根结点，再遍历左子树，最后遍历右子树。可以记作 Root-Left-Right。",
                    "每到一个结点，先输出它的值，然后递归处理左孩子和右孩子。",
                    "如果当前结点为空，直接返回，不执行输出和后续递归。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* left;\n    Node* right;\n};\n\nvoid preorder(Node* root) {\n    if (root == nullptr) {\n        return;\n    }\n    std::cout << root->value << ' '; // 先访问根\n    preorder(root->left);\n    preorder(root->right);\n}\n\nvoid destroy(Node* root) {\n    if (root == nullptr) return;\n    destroy(root->left);\n    destroy(root->right);\n    delete root;\n}\n\nint main() {\n    Node* root = new Node{1, new Node{2, nullptr, nullptr}, new Node{3, nullptr, nullptr}};\n    preorder(root);\n    std::cout << '\\n';\n    destroy(root);\n    return 0;\n}",
                "input": "",
                "output": "1 2 3",
            },
            {
                "heading": "三、中序遍历：左、根、右",
                "paragraphs": [
                    "中序遍历的顺序是先遍历左子树，再访问根结点，最后遍历右子树。可以记作 Left-Root-Right。",
                    "对于二叉搜索树，中序遍历会得到按从小到大排列的结点值；这是二叉搜索树的重要性质之一，后续会学习。",
                    "中序遍历并不是把所有结点都先左后右，而是每个结点都遵循左子树、根、右子树的递归规则。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* left;\n    Node* right;\n};\n\nvoid inorder(Node* root) {\n    if (root == nullptr) return;\n    inorder(root->left);\n    std::cout << root->value << ' '; // 左子树之后访问根\n    inorder(root->right);\n}\n\nint main() {\n    Node* root = new Node{1, new Node{2, nullptr, nullptr}, new Node{3, nullptr, nullptr}};\n    inorder(root);\n    std::cout << '\\n';\n    delete root->left;\n    delete root->right;\n    delete root;\n    return 0;\n}",
                "input": "",
                "output": "2 1 3",
            },
            {
                "heading": "四、后序遍历：左、右、根",
                "paragraphs": [
                    "后序遍历的顺序是先遍历左子树，再遍历右子树，最后访问根结点。可以记作 Left-Right-Root。",
                    "后序遍历适合需要先处理孩子、再处理父结点的场景，例如按照树结构释放结点时，通常先处理左右子树，再删除当前结点。",
                    "三种遍历访问的结点集合相同，每个非空结点都会访问一次，只是输出顺序不同。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* left;\n    Node* right;\n};\n\nvoid postorder(Node* root) {\n    if (root == nullptr) return;\n    postorder(root->left);\n    postorder(root->right);\n    std::cout << root->value << ' '; // 最后访问根\n}\n\nint main() {\n    Node* root = new Node{1, new Node{2, nullptr, nullptr}, new Node{3, nullptr, nullptr}};\n    postorder(root);\n    std::cout << '\\n';\n    delete root->left;\n    delete root->right;\n    delete root;\n    return 0;\n}",
                "input": "",
                "output": "2 3 1",
            },
            {
                "heading": "五、手动推演三种遍历",
                "paragraphs": [
                    "对于根为 1、左孩子为 2、右孩子为 3 的简单二叉树，前序是 1 2 3，中序是 2 1 3，后序是 2 3 1。",
                    "做题时可以在每个结点旁边标记访问顺序：前序在第一次到达结点时访问；中序在左子树完成后访问；后序在左右子树都完成后访问。",
                    "如果树形更复杂，就按递归规则逐层展开，不要凭图形从左到右猜测。空孩子对应 nullptr，直接结束该分支。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把前序遍历写成左、根、右。",
                "why": "前序遍历先访问根结点，再访问左、右子树。",
                "fix": "记住前序的 Root 在最前面。",
            },
            {
                "mistake": "把中序遍历写成根、左、右。",
                "why": "中序遍历先完成左子树，再访问根，最后访问右子树。",
                "fix": "记住中序的 Root 在中间。",
            },
            {
                "mistake": "把后序遍历写成根、左、右。",
                "why": "后序遍历最后才访问根结点。",
                "fix": "记住后序的 Root 在最后。",
            },
            {
                "mistake": "忘记判断 root 是否为 nullptr。",
                "why": "空结点没有可访问的数据成员，也不能继续递归访问孩子。",
                "fix": "在遍历函数开头写 if (root == nullptr) return;。",
            },
            {
                "mistake": "递归调用时把左右孩子顺序写错。",
                "why": "左右子树是不同位置，交换后会改变遍历结果。",
                "fix": "按遍历定义逐行写出 left 和 right 的调用顺序。",
            },
            {
                "mistake": "认为三种遍历访问的结点数量不同。",
                "why": "它们访问的是同一棵树的所有非空结点，只是顺序不同。",
                "fix": "检查每个非空结点是否恰好输出一次。",
            },
            {
                "mistake": "只凭图形位置从左到右写序列。",
                "why": "根结点访问时机由遍历规则决定，不是简单的视觉顺序。",
                "fix": "在每个结点标出根、左、右的处理顺序，再递归展开。",
            },
        ],
        "exercises": [
            {
                "id": "tree-traversal-ex1",
                "level": "基础",
                "prompt": "一棵二叉树根为 1，左孩子为 2，右孩子为 3。它的前序遍历是什么？",
                "input": "",
                "output": "1 2 3",
                "hint": "前序是根、左、右。",
            },
            {
                "id": "tree-traversal-ex2",
                "level": "基础",
                "prompt": "同一棵根为 1、左孩子为 2、右孩子为 3 的二叉树，中序遍历是什么？",
                "input": "",
                "output": "2 1 3",
                "hint": "中序是左、根、右。",
            },
            {
                "id": "tree-traversal-ex3",
                "level": "提高一点",
                "prompt": "同一棵根为 1、左孩子为 2、右孩子为 3 的二叉树，后序遍历是什么？",
                "input": "",
                "output": "2 3 1",
                "hint": "后序是左、右、根。",
            },
        ],
        "summary": [
            "遍历是按照规则访问树中的所有结点。",
            "前序遍历：根、左、右。",
            "中序遍历：左、根、右。",
            "后序遍历：左、右、根。",
            "递归遍历遇到 nullptr 时立即返回。",
            "三种遍历访问相同结点，区别在于根结点访问时机。",
        ],
        "mastery_check": [
            "我能解释二叉树遍历的含义。",
            "我能说出前序遍历的顺序。",
            "我能说出中序遍历的顺序。",
            "我能说出后序遍历的顺序。",
            "我能使用递归写出三种遍历函数。",
            "我知道 nullptr 是递归遍历的结束条件。",
            "我能根据一棵小树手动写出三种遍历序列。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课使用最小二叉树示例建立三种深度优先遍历顺序，所有动态创建结点均在示例中释放。复杂树形遍历题待后续分层安排；洛谷题号待核验。",
    }
]
