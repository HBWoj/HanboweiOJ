"""Beginner lesson on C++ unions."""

UNION_LESSONS = [
    {
        "id": "beginner.cpp.union.lesson-01",
        "knowledge_point_id": "beginner.cpp.union",
        "title": "联合体：认识成员共享存储空间",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 45,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [11],
            "knowledge": "了解联合体成员共享存储空间的特点。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "理解结构体的定义和成员访问。",
            "认识 int、float 等基本数据类型。",
            "会使用 sizeof 查看类型或对象占用的字节数。",
        ],
        "objectives": [
            "理解联合体使用 union 关键字定义。",
            "知道联合体的不同成员共享同一块存储空间。",
            "能定义联合体变量并使用点号访问成员。",
            "理解联合体大小至少足以容纳最大成员。",
            "能区分结构体成员各自存储与联合体成员共享存储。",
            "知道同一时刻应明确当前使用的是哪个成员。",
            "理解联合体适合节省空间但需要谨慎管理成员状态。",
        ],
        "core_idea": "联合体的所有成员共享同一块存储空间。给一个成员写入数据，会占用这块共享空间，因此不能像结构体那样把所有成员的值都当作同时独立保存。",
        "classroom_exercises": [
            "定义包含 int 和 double 成员的联合体，分别查看成员类型和联合体大小。",
            "比较同样包含 int、double 两个成员的 struct 和 union 的大小，并解释为什么不同。",
        ],
        "next_lesson": "指针基础：学习变量地址、指针变量以及通过指针访问数据。",
        "sections": [
            {
                "heading": "一、联合体是什么",
                "paragraphs": [
                    "结构体可以把多个相关成员组合在一起，每个成员都有自己的存储空间。联合体也能组合多个成员，但它们使用同一块存储空间。",
                    "使用 union 关键字定义联合体。联合体变量的不同成员从同一块存储区域开始使用，因此这些成员不能被当作彼此独立的多个变量。",
                    "联合体常用于某些场景下同一份数据可能具有不同解释方式的情况，也可以在特定设计中节省存储空间。但使用时必须清楚当前有效成员。",
                ],
            },
            {
                "heading": "二、定义联合体并访问成员",
                "paragraphs": [
                    "联合体定义形式与结构体相似，只是把 struct 换成 union。下面的 Data 有 intValue 和 doubleValue 两个成员。",
                    "定义变量后，可以通过点号访问成员，例如 data.intValue。写入一个成员时，使用的是联合体的共享存储空间。",
                    "初学阶段应明确一次只使用当前写入的成员；不要写入一个成员后，又把另一个不同类型成员当作仍保存着原值的独立变量来读取。",
                ],
                "code": "#include <iostream>\n\nunion Data {\n    int intValue;\n    double doubleValue;\n};\n\nint main() {\n    Data data;\n    data.intValue = 42; // 当前写入并使用 intValue\n    std::cout << data.intValue << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "42",
            },
            {
                "heading": "三、联合体的大小",
                "paragraphs": [
                    "联合体成员共享存储空间，因此联合体大小通常至少能容纳其中最大的成员，并且还要满足类型对齐要求。",
                    "例如联合体包含 int 和 double，联合体大小通常不会小于 double 的大小。在常见的 64 位 GNU++17 环境中，这个例子通常输出 8；具体大小仍由编译器、平台和对齐规则决定，不能把某个机器上的数字当成所有平台都固定不变。",
                    "可以使用 sizeof(Data) 或 sizeof(data) 查看当前编译环境中的大小。sizeof 的结果单位是字节。",
                ],
                "code": "#include <iostream>\n\nunion Data {\n    int intValue;\n    double doubleValue;\n    char letter;\n};\n\nint main() {\n    std::cout << sizeof(Data) << '\\n'; // 大小由成员大小和对齐规则决定\n    return 0;\n}",
                "input": "",
                "output": "8",
            },
            {
                "heading": "四、与结构体比较",
                "paragraphs": [
                    "结构体的成员各自保存数据，一个 Student 对象可以同时保存 age 和 score。联合体的成员共享存储空间，写入其中一个成员会使用这块共享空间。",
                    "因此，结构体通常用于把一组需要同时存在的数据组合起来；联合体用于多个成员在设计上互斥、同一时刻只需要其中一种数据的情况。",
                    "两者都可以定义变量、通过点号访问成员，也都可以包含不同类型的成员，但存储方式和使用约束不同。",
                ],
                "code": "#include <iostream>\n\nstruct Record {\n    int number;\n    char grade;\n};\n\nunion Choice {\n    int number;\n    char grade;\n};\n\nint main() {\n    Record r = {7, 'A'}; // 两个成员同时保存\n    Choice c;\n    c.number = 7; // 联合体当前使用 number 成员\n    std::cout << r.number << ' ' << r.grade << '\\n';\n    std::cout << c.number << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "7 A\n7",
            },
            {
                "heading": "五、联合体的使用注意事项",
                "paragraphs": [
                    "联合体成员共享存储，程序设计必须记录当前写入并准备使用的是哪个成员。若需要在多种数据类型之间切换，通常还要额外保存一个标记，表示当前选择。",
                    "不要把联合体当作结构体使用，也不要在没有正确理解 C++ 对象生命周期和类型规则时，随意读取最后写入成员之外的其他成员。",
                    "如果只是保存一组需要同时使用的数据，优先使用结构体。只有当成员确实互斥且空间布局有明确需求时，才考虑联合体。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "认为联合体的所有成员都能同时独立保存各自的值。",
                "why": "联合体成员共享同一块存储空间。",
                "fix": "明确当前使用的成员；需要同时保存多个字段时使用结构体。",
            },
            {
                "mistake": "把 struct 和 union 的存储方式混淆。",
                "why": "结构体成员各自占有存储，联合体成员共享存储。",
                "fix": "用一句话记忆：struct 成员同时存在，union 成员共享空间。",
            },
            {
                "mistake": "写入一个成员后，直接把另一个不同类型成员当作旧值读取。",
                "why": "共享存储已经被当前成员使用，其他成员不能被当作独立保存的值。",
                "fix": "只读取当前有效成员，并显式管理成员状态。",
            },
            {
                "mistake": "认为联合体大小等于所有成员大小之和。",
                "why": "成员共享存储空间，大小主要由最大成员和对齐要求决定。",
                "fix": "使用 sizeof 在当前编译环境中查看，不用简单求和。",
            },
            {
                "mistake": "认为 sizeof 的结果在所有平台都完全相同。",
                "why": "类型大小和对齐规则可能随平台和编译环境变化。",
                "fix": "理解大小关系，具体字节数以当前环境为准。",
            },
            {
                "mistake": "只是为了少写几个变量就使用联合体。",
                "why": "联合体需要额外管理当前成员，误用会带来复杂问题。",
                "fix": "优先选择表达意图更清楚的结构体，确有互斥存储需求时再使用 union。",
            },
            {
                "mistake": "忘记联合体定义结尾的分号。",
                "why": "联合体类型定义同样需要分号结束。",
                "fix": "检查最后一个花括号后是否有分号。",
            },
        ],
        "exercises": [
            {
                "id": "union-ex1",
                "level": "基础",
                "prompt": "定义 union Number，包含 int i 和 double d。定义变量 n，写入 n.i=25 并输出 n.i。",
                "input": "",
                "output": "25",
                "hint": "本题只写入并读取同一个成员 i。",
            },
            {
                "id": "union-ex2",
                "level": "基础",
                "prompt": "联合体包含 int 和 double 两个成员，它的大小是否应该简单等于 sizeof(int)+sizeof(double)？",
                "input": "",
                "output": "不应该。成员共享存储，大小由最大成员和对齐规则决定。",
                "hint": "联合体成员不是分别占用一段独立空间。",
            },
            {
                "id": "union-ex3",
                "level": "提高一点",
                "prompt": "如果一条记录需要同时保存整数编号和字符等级，应该优先选择 struct 还是 union？",
                "input": "",
                "output": "struct",
                "hint": "两个字段需要同时存在，应该各自保存数据。",
            },
        ],
        "summary": [
            "联合体使用 union 关键字定义。",
            "联合体的不同成员共享同一块存储空间。",
            "联合体大小通常至少能容纳最大成员，并满足对齐要求。",
            "结构体成员各自保存数据，联合体成员共享存储。",
            "联合体需要明确当前有效成员，不应把其他成员当作独立旧值读取。",
            "需要同时保存多个字段时优先使用结构体。",
        ],
        "mastery_check": [
            "我能使用 union 定义联合体。",
            "我知道联合体成员共享存储空间。",
            "我能通过点号访问当前使用的成员。",
            "我知道联合体大小不等于所有成员大小之和。",
            "我知道 sizeof 结果可能与平台和对齐规则有关。",
            "我能解释结构体和联合体的存储区别。",
            "我知道什么时候应优先使用结构体而不是联合体。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课以基础类型成员讲解共享存储和 struct/union 的差异，不演示读取非当前活动成员的类型重解释技巧；实际使用必须遵守 C++ 对象生命周期规则。洛谷题号待核验。",
    }
]
