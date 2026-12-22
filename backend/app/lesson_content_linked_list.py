"""Beginner lesson on linked lists."""

LINKED_LIST_LESSONS = [
    {
        "id": "beginner.ds.linked_list.lesson-01",
        "knowledge_point_id": "beginner.ds.linked_list",
        "title": "链表：用结点和连接关系保存数据",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 65,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [12],
            "knowledge": "理解结点、指针连接及链表的基本操作。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解结构体和指针的基本概念。",
            "会使用循环遍历数组。",
            "知道指针必须指向有效对象，且对象有生命周期。",
        ],
        "objectives": [
            "理解链表由结点组成，每个结点保存数据和连接信息。",
            "能定义包含数据域和 next 指针的单链表结点。",
            "理解头指针、尾结点和空指针的含义。",
            "能遍历单链表并依次访问结点数据。",
            "能在链表头部插入一个新结点。",
            "理解链表与数组在存储组织和访问方式上的区别。",
            "知道动态创建的结点需要合理释放，避免内存泄漏。",
        ],
        "core_idea": "链表由一个个结点组成，每个结点保存数据和指向下一个结点的指针。链表不要求元素在内存中连续排列，而是通过指针把结点连接起来。",
        "classroom_exercises": [
            "画出三个结点组成的单链表，标出 head、每个 next 和 nullptr。",
            "编写遍历程序，依次输出链表中的数据，并在程序结束前释放创建的结点。",
        ],
        "next_lesson": "栈：理解后进先出，以及入栈、出栈和栈顶操作。",
        "sections": [
            {
                "heading": "一、链表由结点连接而成",
                "paragraphs": [
                    "数组中的元素按下标连续组织；链表中的元素则由结点连接起来。每个结点除了保存数据，还保存下一个结点的位置。",
                    "单链表结点通常包含两个部分：数据域保存实际数据，next 指针保存下一个结点的地址。",
                    "链表的第一个结点由头指针 head 指向；最后一个结点的 next 通常是 nullptr，表示后面没有结点。",
                ],
            },
            {
                "heading": "二、定义结点并建立链表",
                "paragraphs": [
                    "可以使用结构体定义结点，例如 struct Node { int value; Node* next; };。value 保存数据，next 指向下一个 Node。",
                    "下面示例创建三个结点，并把它们连接成 10 -> 20 -> 30 -> nullptr。head 保存第一个结点的地址。",
                    "每个使用 new 创建的结点，在不再需要时都应使用 delete 释放。示例在程序结束前逐个释放结点。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* next;\n};\n\nint main() {\n    Node* first = new Node{10, nullptr};\n    Node* second = new Node{20, nullptr};\n    Node* third = new Node{30, nullptr};\n\n    first->next = second;\n    second->next = third;\n    Node* head = first;\n\n    std::cout << head->value << '\\n';\n\n    delete third;\n    delete second;\n    delete first;\n    return 0;\n}",
                "input": "",
                "output": "10",
            },
            {
                "heading": "三、遍历单链表",
                "paragraphs": [
                    "遍历时先让一个指针 p 指向 head，然后重复执行两步：访问当前结点的数据；把 p 移动到 p->next。",
                    "当 p 变成 nullptr 时，说明已经走过最后一个结点，遍历结束。",
                    "访问 p->value 前必须确认 p 不为空。若 head 一开始就是 nullptr，说明链表为空，循环体不会执行。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* next;\n};\n\nint main() {\n    Node* head = new Node{10, new Node{20, new Node{30, nullptr}}};\n    for (Node* p = head; p != nullptr; p = p->next) {\n        std::cout << p->value << ' ';\n    }\n    std::cout << '\\n';\n\n    while (head != nullptr) {\n        Node* nextNode = head->next;\n        delete head;\n        head = nextNode;\n    }\n    return 0;\n}",
                "input": "",
                "output": "10 20 30",
            },
            {
                "heading": "四、在链表头部插入结点",
                "paragraphs": [
                    "头插法可以在链表最前面加入一个新结点。先创建新结点，让它的 next 指向原来的 head，再把 head 更新为新结点。",
                    "顺序不能颠倒。如果先把 head 改成新结点，就可能失去原链表的入口。",
                    "头插操作只需要修改少量指针，不需要像数组那样整体移动已有元素。插入后要记得通过新的 head 访问链表。",
                ],
                "code": "#include <iostream>\n\nstruct Node {\n    int value;\n    Node* next;\n};\n\nint main() {\n    Node* head = new Node{20, new Node{30, nullptr}};\n    Node* newNode = new Node{10, head}; // 新结点先连接原链表\n    head = newNode; // 再更新头指针\n\n    for (Node* p = head; p != nullptr; p = p->next) {\n        std::cout << p->value << ' ';\n    }\n    std::cout << '\\n';\n\n    while (head != nullptr) {\n        Node* nextNode = head->next;\n        delete head;\n        head = nextNode;\n    }\n    return 0;\n}",
                "input": "",
                "output": "10 20 30",
            },
            {
                "heading": "五、链表与数组的区别",
                "paragraphs": [
                    "数组支持通过下标直接访问元素，例如 a[5]；单链表通常需要从头结点开始，沿 next 指针逐个寻找目标结点。",
                    "链表插入和删除结点时，若已经找到正确位置，通常只需修改相关连接；数组在中间插入或删除时，可能需要移动后续元素。",
                    "链表并不总是比数组好。需要大量随机下标访问时，数组或 vector 更方便；需要动态连接结点时，链表才有合适的使用场景。",
                ],
            },
            {
                "heading": "六、指针与内存管理安全",
                "paragraphs": [
                    "new 创建的结点需要在合适时机 delete。释放前要保存下一个结点的地址，否则删除当前结点后就无法安全继续遍历。",
                    "不要对 nullptr 使用 ->，也不要在 delete 后继续访问已经释放的结点。释放结点后，原指针不再能用于访问该对象。",
                    "本课示例使用简单的单链表，重点是结点连接和遍历。更复杂的删除、尾插和双向链表会在后续数据结构学习中逐步展开。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "忘记给最后一个结点的 next 设置 nullptr。",
                "why": "遍历时无法识别链表结束，可能继续访问无效地址。",
                "fix": "建立链表时明确把尾结点 next 设为 nullptr。",
            },
            {
                "mistake": "遍历时没有判断当前指针是否为 nullptr。",
                "why": "空链表或遍历到尾部时不能继续访问成员。",
                "fix": "使用 p != nullptr 作为遍历条件。",
            },
            {
                "mistake": "头插时先更新 head，导致原链表入口丢失。",
                "why": "新结点还没有连接原链表，旧的 head 地址就被覆盖。",
                "fix": "先让 newNode->next = head，再执行 head = newNode。",
            },
            {
                "mistake": "释放当前结点后才尝试读取它的 next。",
                "why": "delete 后结点对象生命周期结束，不能继续访问其成员。",
                "fix": "先保存 nextNode，再 delete 当前结点，最后移动到 nextNode。",
            },
            {
                "mistake": "忘记释放 new 创建的结点。",
                "why": "动态分配的内存不再使用时需要释放，否则会造成内存泄漏。",
                "fix": "遍历链表并逐个 delete，或使用后续学习的智能管理方式。",
            },
            {
                "mistake": "把链表当作可以直接使用整数下标访问的数组。",
                "why": "单链表没有连续下标存储，访问第 k 个结点通常需要从头遍历。",
                "fix": "使用指针沿 next 逐个移动到目标结点。",
            },
            {
                "mistake": "认为链表任何操作都比数组快。",
                "why": "链表随机访问需要遍历，额外指针也会占用空间。",
                "fix": "根据访问方式、插入删除位置和数据规模选择结构。",
            },
        ],
        "exercises": [
            {
                "id": "linked-list-ex1",
                "level": "基础",
                "prompt": "一个单链表有三个结点，数据依次为 4、7、9。最后一个结点的 next 应该指向什么？",
                "input": "",
                "output": "nullptr",
                "hint": "nullptr 表示后面没有下一个结点。",
            },
            {
                "id": "linked-list-ex2",
                "level": "基础",
                "prompt": "遍历单链表时，当前指针 p 应如何移动到下一个结点？",
                "input": "",
                "output": "p = p->next",
                "hint": "next 成员保存下一个结点的地址。",
            },
            {
                "id": "linked-list-ex3",
                "level": "提高一点",
                "prompt": "头插新结点时，应该先设置 newNode->next=head，还是先设置 head=newNode？",
                "input": "",
                "output": "先设置 newNode->next=head，再设置 head=newNode。",
                "hint": "先连接旧链表，再更新入口指针。",
            },
        ],
        "summary": [
            "单链表由结点组成，每个结点保存数据和 next 指针。",
            "head 指向第一个结点，尾结点 next 通常为 nullptr。",
            "遍历时访问当前结点，再沿 next 移动。",
            "头插时先连接原链表，再更新 head。",
            "链表访问第 k 个结点通常需要从头逐个遍历。",
            "new 创建的结点在不再使用时需要 delete，释放后不能继续访问。",
        ],
        "mastery_check": [
            "我能定义包含数据域和 next 指针的结点。",
            "我能解释 head 和 nullptr 的作用。",
            "我能建立多个结点组成的单链表。",
            "我能使用循环遍历链表。",
            "我能正确完成链表头插。",
            "我知道释放结点前要保存下一个结点地址。",
            "我能比较链表和数组的访问特点。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课使用基础单链表和显式 new/delete 建立指针连接概念，示例均释放所创建结点。暂不引入双向链表、循环链表和复杂内存管理；洛谷题号待核验。",
    }
]
