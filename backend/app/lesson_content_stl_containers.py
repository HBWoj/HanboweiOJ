"""Beginner lesson on common STL containers."""

STL_CONTAINER_LESSONS = [
    {
        "id": "beginner.cpp.stl_containers.lesson-01",
        "knowledge_point_id": "beginner.cpp.stl_containers",
        "title": "基础 STL 容器：认识 vector、stack、queue 和 list",
        "stage": "beginner",
        "difficulty": 4,
        "duration_minutes": 65,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [12],
            "knowledge": "认识 stack、queue、list 和 vector 的基本用途。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解数组、结构体和循环。",
            "会使用函数、头文件和命名空间。",
            "认识 STL 基础工具函数 min、max、swap 和 sort。",
        ],
        "objectives": [
            "理解 STL 容器用于组织和管理一组数据。",
            "认识 vector 的动态数组特点和常见操作。",
            "理解 stack 的后进先出特点。",
            "理解 queue 的先进先出特点。",
            "认识 list 的链表式序列特点。",
            "能根据任务特点选择合适容器。",
            "理解不同容器的操作接口不同，不能混用。",
        ],
        "core_idea": "STL 容器帮助程序保存和管理多个数据。不同容器有不同的组织方式和操作规则：vector 适合动态数组，stack 适合后进先出，queue 适合先进先出，list 适合频繁在序列中间插入和删除的场景。",
        "classroom_exercises": [
            "使用 vector 保存输入的整数并输出，比较它与固定长度数组的使用方式。",
            "分别使用 stack 和 queue 保存三个数字，观察取出顺序有什么不同。",
        ],
        "next_lesson": "链表：理解结点、指针连接以及链表的基本操作。",
        "sections": [
            {
                "heading": "一、什么是 STL 容器",
                "paragraphs": [
                    "STL 是 C++ 标准库中的一组通用工具，其中容器用于保存一组数据。容器帮我们管理元素的组织方式和常见操作。",
                    "不同容器适合不同任务。选择容器时，先考虑数据怎样加入、怎样访问、怎样删除，而不是只看哪种容器名称熟悉。",
                    "本课认识四种基础容器：vector、stack、queue 和 list。它们都需要包含对应头文件，并通过 std 命名空间使用。",
                ],
            },
            {
                "heading": "二、vector：可以自动调整大小的数组",
                "paragraphs": [
                    "vector 是动态数组容器，可以根据需要增加或减少元素数量。使用前包含 <vector>，例如 std::vector<int> a;。",
                    "push_back(x) 可以在末尾添加元素，size() 可以获取元素数量，使用下标 a[i] 访问元素。vector 的下标同样从 0 开始。",
                    "vector 适合需要按下标访问、并且元素数量可能变化的序列。访问前仍要保证下标小于 size()。",
                ],
                "code": "#include <iostream>\n#include <vector>\n\nint main() {\n    std::vector<int> a;\n    a.push_back(10);\n    a.push_back(20);\n    a.push_back(30);\n    std::cout << a.size() << '\\n';\n    for (std::size_t i = 0; i < a.size(); ++i) {\n        std::cout << a[i] << ' ';\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3\n10 20 30",
            },
            {
                "heading": "三、stack：后进先出",
                "paragraphs": [
                    "stack 是栈，遵循后进先出（LIFO）：最后放进去的元素最先取出来。可以把它想象成一叠盘子，只能从最上面放入和取出。",
                    "常见操作有 push(x) 入栈、top() 查看栈顶元素、pop() 删除栈顶元素、empty() 判断是否为空。",
                    "pop() 只删除元素，不会返回元素值。需要先用 top() 读取栈顶，再调用 pop() 删除。访问 top() 前要确保栈不为空。",
                ],
                "code": "#include <iostream>\n#include <stack>\n\nint main() {\n    std::stack<int> st;\n    st.push(1);\n    st.push(2);\n    st.push(3);\n    while (!st.empty()) {\n        std::cout << st.top() << ' ';\n        st.pop();\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3 2 1",
            },
            {
                "heading": "四、queue：先进先出",
                "paragraphs": [
                    "queue 是队列，遵循先进先出（FIFO）：最早放进去的元素最先取出来。可以把它想象成排队，先来的人先离开。",
                    "常见操作有 push(x) 入队、front() 查看队首、back() 查看队尾、pop() 删除队首、empty() 判断是否为空。",
                    "和 stack 一样，queue 的 pop() 只删除元素，不会返回元素值。访问 front() 前要确保队列不为空。",
                ],
                "code": "#include <iostream>\n#include <queue>\n\nint main() {\n    std::queue<int> q;\n    q.push(1);\n    q.push(2);\n    q.push(3);\n    while (!q.empty()) {\n        std::cout << q.front() << ' ';\n        q.pop();\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "1 2 3",
            },
            {
                "heading": "五、list：链表式序列",
                "paragraphs": [
                    "list 是双向链表容器，元素通过链接关系组织。它支持在已知位置附近插入和删除元素，但不能像 vector 一样通过整数下标快速访问任意位置。",
                    "常见操作包括 push_back(x)、push_front(x)、pop_back() 和 pop_front()。使用前包含 <list>。",
                    "选择 list 不能只因为它名字里有 list。若需要频繁随机下标访问，vector 通常更合适；若需要在序列中间进行已定位的插入和删除，list 才可能有优势。",
                ],
                "code": "#include <iostream>\n#include <list>\n\nint main() {\n    std::list<int> values;\n    values.push_back(2);\n    values.push_front(1);\n    values.push_back(3);\n    for (int x : values) {\n        std::cout << x << ' ';\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "1 2 3",
            },
            {
                "heading": "六、怎样选择容器",
                "paragraphs": [
                    "需要动态长度并经常按下标访问，优先考虑 vector；需要后进先出，使用 stack；需要先进先出，使用 queue；需要链表式插入删除时，再考虑 list。",
                    "容器有自己的操作规则。stack 没有下标访问，queue 不能像数组一样随意访问中间元素，list 也不支持通过整数下标直接访问元素。",
                    "使用前检查容器是否为空、下标是否有效，以及操作是否符合容器接口。容器让代码更方便，但仍需要理解它的行为和复杂度。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "使用容器却忘记包含对应头文件。",
                "why": "vector、stack、queue 和 list 分别由各自的头文件提供。",
                "fix": "使用哪个容器就包含对应头文件：<vector>、<stack>、<queue> 或 <list>。",
            },
            {
                "mistake": "把 stack 当作先进先出结构。",
                "why": "stack 遵循后进先出，最后入栈的元素最先出栈。",
                "fix": "用盘子堆理解：只能从顶部放入和取出。",
            },
            {
                "mistake": "把 queue 当作后进先出结构。",
                "why": "queue 遵循先进先出，最早入队的元素最先出队。",
                "fix": "用排队理解：先来的人先离开。",
            },
            {
                "mistake": "以为 stack::pop() 或 queue::pop() 会返回被删除的值。",
                "why": "pop() 只删除元素，不返回元素值。",
                "fix": "先用 top() 或 front() 读取，再调用 pop()。",
            },
            {
                "mistake": "容器为空时访问 top() 或 front()。",
                "why": "空容器没有可访问的栈顶或队首元素。",
                "fix": "先判断 !empty()，再读取元素。",
            },
            {
                "mistake": "认为 list 可以像 vector 一样使用 a[i]。",
                "why": "list 是链表式序列，不支持通过整数下标随机访问。",
                "fix": "需要下标访问时选择 vector；遍历 list 使用迭代器或范围 for。",
            },
            {
                "mistake": "不考虑任务特点，随意选择容器。",
                "why": "不同容器的访问方式和操作效率不同。",
                "fix": "根据是否需要下标访问、先进先出、后进先出或中间插入删除来选择。",
            },
        ],
        "exercises": [
            {
                "id": "stl-containers-ex1",
                "level": "基础",
                "prompt": "向 stack 依次压入 4、5、6，再连续弹出并输出，输出顺序是什么？",
                "input": "",
                "output": "6 5 4",
                "hint": "stack 是后进先出。",
            },
            {
                "id": "stl-containers-ex2",
                "level": "基础",
                "prompt": "向 queue 依次加入 4、5、6，再连续出队并输出，输出顺序是什么？",
                "input": "",
                "output": "4 5 6",
                "hint": "queue 是先进先出。",
            },
            {
                "id": "stl-containers-ex3",
                "level": "提高一点",
                "prompt": "如果需要保存数量会变化、并且经常通过下标访问的整数序列，四种容器中通常优先选择哪一种？",
                "input": "",
                "output": "vector",
                "hint": "vector 是支持下标访问的动态数组容器。",
            },
        ],
        "summary": [
            "STL 容器用于组织和管理一组数据。",
            "vector 是动态数组，支持下标访问和末尾添加元素。",
            "stack 遵循后进先出，使用 top() 查看栈顶、pop() 删除栈顶。",
            "queue 遵循先进先出，使用 front() 查看队首、pop() 删除队首。",
            "list 是双向链表，不支持像 vector 那样的整数下标随机访问。",
            "访问 top()、front() 或下标前，要检查容器是否为空和范围是否合法。",
            "根据任务特点选择容器，不要只凭名称或习惯决定。",
        ],
        "mastery_check": [
            "我能解释 STL 容器的用途。",
            "我能使用 vector 保存和遍历动态长度数据。",
            "我能解释 stack 的后进先出特点。",
            "我能解释 queue 的先进先出特点。",
            "我知道 pop() 只删除元素，不返回元素值。",
            "我知道 list 不支持整数下标随机访问。",
            "我能根据任务特点选择合适容器。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课按大纲介绍 vector、stack、queue 和 list 的基本用途，不展开迭代器、关联式容器和复杂容器适配器。练习重点是容器行为和接口区别；洛谷题号待核验。",
    }
]
