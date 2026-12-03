"""Beginner lesson on the queue data structure."""

QUEUE_LESSONS = [
    {
        "id": "beginner.ds.queue.lesson-01",
        "knowledge_point_id": "beginner.ds.queue",
        "title": "队列：理解先进先出和基本操作",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [12],
            "knowledge": "理解先进先出及入队、出队操作。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解数组和下标。",
            "会使用循环和条件判断。",
            "认识 STL queue 的基本用途。",
        ],
        "objectives": [
            "理解队列是一种先进先出的数据结构。",
            "能解释队首、队尾、入队和出队的含义。",
            "能使用数组和 front、rear 模拟简单队列。",
            "能判断队列是否为空或已满。",
            "理解入队和出队操作的边界条件。",
            "能区分查看队首与删除队首。",
            "能举出队列在排队和广度优先处理中的应用。",
        ],
        "core_idea": "队列从队尾加入元素，从队首取出元素。最早进入队列的元素最先离开，因此队列遵循先进先出（FIFO）。",
        "classroom_exercises": [
            "依次把 2、4、6 入队，再连续出队，写出元素离开的顺序。",
            "使用数组模拟一个容量为 5 的简单队列，测试空队列出队和满队列入队。",
        ],
        "next_lesson": "二叉树基础：认识树、根结点、子结点和二叉树的基本性质。",
        "sections": [
            {
                "heading": "一、队列是什么",
                "paragraphs": [
                    "队列可以想象成排队买票：先到的人先接受服务，后来的人排在后面。",
                    "最早进入队列的元素最先离开，这叫先进先出，英文是 First In First Out，简称 FIFO。",
                    "队首是取出元素的一端，队尾是加入元素的一端。入队从队尾进行，出队从队首进行。",
                ],
            },
            {
                "heading": "二、队列的基本操作",
                "paragraphs": [
                    "入队（enqueue）表示把新元素加入队尾；出队（dequeue）表示删除队首元素；查看队首只读取队首元素，不删除它。",
                    "还需要判断队列是否为空。空队列没有队首元素，不能出队或读取队首；使用固定容量数组时，还要判断队列是否已满。",
                    "队列与栈不同：栈只在一端进行主要操作，队列在队尾加入、队首取出。",
                ],
            },
            {
                "heading": "三、用数组模拟简单队列",
                "paragraphs": [
                    "可以使用数组保存元素，再用 front 指向队首、rear 指向队尾。这里先学习不循环复用空间的简单队列。",
                    "约定 front=0、rear=-1 表示空队列。入队前检查 rear 是否达到数组最后一个下标；确认未满后 rear 加 1，再把新元素放到 a[rear]。",
                    "出队时检查 front 是否大于 rear；确认非空后 front 加 1。这个简单实现不会重新使用前面已经空出来的位置，后续可以学习循环队列解决空间复用问题。",
                ],
                "code": "#include <iostream>\n\nint main() {\n    const int CAPACITY = 5;\n    int a[CAPACITY];\n    int front = 0;\n    int rear = -1; // front > rear 表示空队列\n\n    // 入队 10\n    if (rear + 1 < CAPACITY) {\n        a[++rear] = 10;\n    }\n    // 入队 20\n    if (rear + 1 < CAPACITY) {\n        a[++rear] = 20;\n    }\n\n    if (front <= rear) {\n        std::cout << a[front] << '\\n'; // 查看队首\n        ++front; // 出队\n    }\n    if (front <= rear) {\n        std::cout << a[front] << '\\n';\n    }\n    return 0;\n}",
                "input": "",
                "output": "10\n20",
            },
            {
                "heading": "四、队列的状态变化",
                "paragraphs": [
                    "假设空队列开始，依次入队 A、B、C，队首是 A，队尾是 C。执行一次出队后，A 离开，新的队首变成 B。",
                    "如果连续出队，元素离开的顺序是 A、B、C，与入队顺序相同。",
                    "在本课的简单数组队列中，front 大于 rear 表示队列为空；rear 等于容量减 1 时不能再继续入队。注意这种实现不能循环利用前面空出的数组位置。",
                ],
            },
            {
                "heading": "五、队列的典型应用",
                "paragraphs": [
                    "排队服务、任务调度和消息处理都可以使用队列思想：先进入的任务先处理。",
                    "图的广度优先搜索（BFS）也会使用队列，按距离层次逐步处理结点。后续学习图和搜索时会进一步使用队列。",
                    "如果需要后进先出，应使用栈；如果需要按下标访问，数组或 vector 更合适。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把队列理解成后进先出。",
                "why": "队列遵循先进先出，最早进入的元素最先离开。",
                "fix": "用排队买票理解：先到的人先接受服务。",
            },
            {
                "mistake": "从队尾出队或从队首入队。",
                "why": "队列规定从队尾加入，从队首取出。",
                "fix": "分别记住 rear 负责入队，front 负责出队。",
            },
            {
                "mistake": "空队列时直接读取队首或出队。",
                "why": "空队列没有有效元素。",
                "fix": "数组模拟时先检查 front <= rear；使用 STL 时先检查 empty()。",
            },
            {
                "mistake": "固定容量队列已满时继续入队。",
                "why": "rear 会超出数组最后一个下标，造成越界。",
                "fix": "入队前检查 rear + 1 < CAPACITY。",
            },
            {
                "mistake": "把查看队首和出队当成同一件事。",
                "why": "查看只读取元素，出队会让队首向后移动。",
                "fix": "先读取 a[front]，需要删除时再增加 front。",
            },
            {
                "mistake": "认为简单数组队列会自动重复使用前面空出的空间。",
                "why": "本课的线性实现只让 rear 向后移动，不会回到数组开头。",
                "fix": "了解这是简单实现的限制，后续可学习循环队列。",
            },
            {
                "mistake": "没有跟踪 front 和 rear 的变化。",
                "why": "连续入队、出队时容易弄错队列中的有效元素范围。",
                "fix": "每次操作后记录 front、rear 和当前队列内容。",
            },
        ],
        "exercises": [
            {
                "id": "queue-ex1",
                "level": "基础",
                "prompt": "依次把 1、2、3 入队，再连续出队，元素离开的顺序是什么？",
                "input": "",
                "output": "1 2 3",
                "hint": "队列是先进先出。",
            },
            {
                "id": "queue-ex2",
                "level": "基础",
                "prompt": "简单数组队列初始 front=0、rear=-1。依次成功入队两个元素后，rear 的值是多少？",
                "input": "",
                "output": "1",
                "hint": "每成功入队一次，rear 增加 1。",
            },
            {
                "id": "queue-ex3",
                "level": "提高一点",
                "prompt": "简单数组队列容量为 5，front=0、rear=2。连续成功出队 3 次后，队列是否为空？",
                "input": "",
                "output": "是，front=3，rear=2，front 大于 rear。",
                "hint": "本课约定 front 大于 rear 表示空队列。",
            },
        ],
        "summary": [
            "队列遵循先进先出（FIFO）。",
            "队尾负责入队，队首负责出队。",
            "查看队首只读取元素，出队会移除队首元素。",
            "简单数组队列可以用 front 和 rear 管理有效区间。",
            "操作前检查空队列和满队列，避免越界。",
            "简单线性队列不能重复利用前面空出的空间，后续可学习循环队列。",
            "排队服务、任务调度和广度优先搜索都可能使用队列。",
        ],
        "mastery_check": [
            "我能解释队列的先进先出特点。",
            "我能区分队首和队尾。",
            "我能区分入队、出队和查看队首。",
            "我能使用数组和 front、rear 模拟简单队列。",
            "我知道 front 大于 rear 表示空队列。",
            "我会检查固定容量队列是否已满。",
            "我能举出队列的一个典型应用。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课先使用不循环复用空间的线性队列帮助理解 front/rear，明确其空间使用限制；循环队列与 STL queue 的进一步应用放在后续内容。洛谷题号待核验。",
    }
]
