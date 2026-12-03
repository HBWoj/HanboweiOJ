"""Beginner lesson on C++ structures."""

STRUCT_LESSONS = [
    {
        "id": "beginner.cpp.struct.lesson-01",
        "knowledge_point_id": "beginner.cpp.struct",
        "title": "结构体：把相关的不同数据组织在一起",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 60,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [11],
            "knowledge": "用结构体组织多个相关字段。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用 int、double、char 和 string 等基本数据类型。",
            "理解数组、函数和变量作用域。",
            "会使用循环输入和处理多条数据。",
        ],
        "objectives": [
            "理解结构体可以把多个相关字段组合成一个新类型。",
            "能使用 struct 定义结构体类型。",
            "能定义结构体变量并使用点号访问成员。",
            "能在定义变量时初始化结构体成员。",
            "能使用结构体数组保存多条记录。",
            "能把结构体作为函数参数或返回值进行简单处理。",
            "理解结构体成员各自保存数据，彼此并不共享存储空间。",
        ],
        "core_idea": "结构体把多个相关的数据成员组合成一个整体类型。每个结构体变量都有自己的一组成员，可以通过变量名和点号访问成员。",
        "classroom_exercises": [
            "定义 Student 结构体，保存姓名、年龄和成绩，并输出一名学生的信息。",
            "定义长度为 n 的结构体数组，输入多名学生的信息并找出成绩最高者。",
        ],
        "next_lesson": "联合体：了解多个成员共享同一块存储空间的特点，并与结构体比较。",
        "sections": [
            {
                "heading": "一、为什么需要结构体",
                "paragraphs": [
                    "一个学生可能有姓名、年龄、学号和成绩。它们类型不同，但共同描述同一个学生。",
                    "如果分别使用很多组变量保存多名学生的信息，容易把姓名、年龄和成绩对应错。结构体可以把一名学生的相关数据组合起来。",
                    "结构体由多个成员组成，每个成员可以有自己的数据类型。定义结构体类型后，就可以像使用 int 一样定义结构体变量。",
                ],
            },
            {
                "heading": "二、定义结构体类型和变量",
                "paragraphs": [
                    "使用 struct 关键字定义结构体，例如 struct Student { int age; double score; };。花括号中列出成员，定义结束后要写分号。",
                    "Student 是新类型的名字；Student s; 定义一个结构体变量 s。每个变量都拥有自己独立的 age 和 score 成员。",
                    "结构体定义通常放在函数外，便于多个函数使用这个类型；也可以根据程序设计需要放在合适作用域中。",
                ],
                "code": "#include <iostream>\n\nstruct Student {\n    int age;\n    double score;\n};\n\nint main() {\n    Student s;\n    s.age = 12;\n    s.score = 95.5;\n    std::cout << s.age << ' ' << s.score << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "12 95.5",
            },
            {
                "heading": "三、使用点号访问成员和初始化",
                "paragraphs": [
                    "结构体变量通过点号 . 访问成员。例如 s.age 表示变量 s 中的 age 成员，s.score 表示成绩成员。",
                    "可以在定义变量时使用花括号初始化，例如 Student s = {12, 95.5};。初始化顺序与结构体成员声明顺序一致。",
                    "也可以先定义变量，再分别给成员赋值。读取或输出成员时，要写成变量名.成员名，不能只写成员名。",
                ],
                "code": "#include <iostream>\n\nstruct Point {\n    int x;\n    int y;\n};\n\nint main() {\n    Point p = {3, 4}; // 按成员声明顺序初始化\n    std::cout << p.x << ' ' << p.y << '\\n';\n    p.x = 8; // 修改 x 成员\n    std::cout << p.x << ' ' << p.y << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "3 4\n8 4",
            },
            {
                "heading": "四、结构体数组：保存多条记录",
                "paragraphs": [
                    "如果要保存多名学生的信息，可以定义 Student students[100];。数组中的每个元素都是一个完整的 Student 结构体变量。",
                    "students[i].age 表示第 i 名学生的年龄；students[i].score 表示第 i 名学生的成绩。数组下标从 0 开始。",
                    "使用循环输入和遍历结构体数组时，要同时看清楚数组下标和成员名。输入数量不能超过数组容量。",
                ],
                "code": "#include <iostream>\n\nstruct Student {\n    int id;\n    int score;\n};\n\nint main() {\n    const int MAXN = 100;\n    int n;\n    std::cin >> n; // 假设 1 <= n <= MAXN\n    Student students[MAXN];\n    for (int i = 0; i < n; ++i) {\n        std::cin >> students[i].id >> students[i].score;\n    }\n    for (int i = 0; i < n; ++i) {\n        std::cout << students[i].id << ' ' << students[i].score << '\\n';\n    }\n    return 0;\n}",
                "input": "2\n1001 88\n1002 93",
                "output": "1001 88\n1002 93",
            },
            {
                "heading": "五、结构体与函数",
                "paragraphs": [
                    "结构体变量可以作为函数参数，也可以作为函数返回值。值传递会复制整个结构体对象；如果希望函数修改调用者的结构体，可以使用引用参数。",
                    "当函数只需要读取结构体而结构体较大时，可以进一步学习 const 引用，避免不必要的复制。本课先通过普通引用理解修改效果。",
                    "结构体只是把多个成员组织在一起，不会自动帮我们完成排序、查找或统计。具体操作仍然需要编写循环、条件和函数。",
                ],
                "code": "#include <iostream>\n\nstruct Student {\n    int id;\n    int score;\n};\n\nvoid addBonus(Student &s) {\n    s.score += 5; // 引用参数会修改原结构体变量\n}\n\nint main() {\n    Student s = {1001, 80};\n    addBonus(s);\n    std::cout << s.id << ' ' << s.score << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "1001 85",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "定义 struct 时忘记结尾的分号。",
                "why": "结构体类型定义是一条声明，花括号后需要分号结束。",
                "fix": "检查结构体最后一个花括号后是否有分号。",
            },
            {
                "mistake": "访问成员时忘记写结构体变量名。",
                "why": "成员属于某个具体结构体对象，需要通过对象访问。",
                "fix": "使用 s.age、s.score 这样的点号表达式。",
            },
            {
                "mistake": "初始化成员时顺序与结构体声明顺序不一致。",
                "why": "花括号聚合初始化按成员声明顺序对应。",
                "fix": "先查看 struct 中成员的排列顺序，再写初始化列表。",
            },
            {
                "mistake": "把结构体数组下标和成员下标混淆。",
                "why": "students[i] 选择第 i 个结构体，后面的 .score 选择该对象的成员。",
                "fix": "按 students[i].score 的顺序理解：先选记录，再选字段。",
            },
            {
                "mistake": "输入的记录数量超过结构体数组容量。",
                "why": "数组只能容纳定义时指定数量的元素。",
                "fix": "根据题目数据范围确定容量，并检查 n 的上限。",
            },
            {
                "mistake": "以为结构体作为值参数时，函数修改会影响原对象。",
                "why": "值传递会复制整个结构体对象。",
                "fix": "需要修改原对象时使用引用参数，并明确函数会产生修改。",
            },
            {
                "mistake": "把结构体误认为联合体，认为成员共用同一块存储。",
                "why": "结构体的不同成员各自保存数据，联合体才是成员共享存储空间。",
                "fix": "记住 struct 的成员同时存在，union 的成员共享存储。",
            },
        ],
        "exercises": [
            {
                "id": "struct-ex1",
                "level": "基础",
                "prompt": "定义 Book 结构体，包含 int id 和 int pages。定义一个变量并初始化为 {101, 250}，输出两个成员。",
                "input": "",
                "output": "101 250",
                "hint": "使用 Book b = {101, 250};，通过 b.id 和 b.pages 访问。",
            },
            {
                "id": "struct-ex2",
                "level": "基础",
                "prompt": "定义 Student 结构体，包含学号 id 和成绩 score。输入 2 名学生的信息，再按输入顺序输出。",
                "input": "2\n1001 80\n1002 95",
                "output": "1001 80\n1002 95",
                "hint": "使用结构体数组和循环，访问方式为 students[i].id。",
            },
            {
                "id": "struct-ex3",
                "level": "提高一点",
                "prompt": "输入 n 名学生的学号和成绩，输出成绩最高的学生学号。保证 n>=1，若最高分并列，输出最先输入的学生学号。",
                "input": "3\n1001 88\n1002 95\n1003 95",
                "output": "1002",
                "hint": "先用第一个学生初始化最高分位置，只在发现严格更高分时更新位置。",
            },
        ],
        "summary": [
            "结构体用一个新类型把多个相关成员组织在一起。",
            "使用 struct 定义类型，花括号后要写分号。",
            "通过对象名.成员名访问具体成员。",
            "花括号初始化按成员声明顺序对应。",
            "结构体数组可以保存多条同类型记录。",
            "结构体可以作为函数参数和返回值；值传递会复制对象，引用传递可以修改原对象。",
            "结构体成员各自保存数据，不像联合体那样共享存储空间。",
        ],
        "mastery_check": [
            "我能定义一个包含不同类型成员的结构体。",
            "我能定义结构体变量并初始化。",
            "我能使用点号访问和修改成员。",
            "我能使用结构体数组保存多条记录。",
            "我能用循环输入和遍历结构体数组。",
            "我知道结构体值传递和引用传递的区别。",
            "我能区分结构体成员与联合体共享存储的特点。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课覆盖结构体定义、成员访问、初始化、结构体数组和函数参数。排序规则、复杂比较和联合体放在后续知识点；洛谷题号待核验。",
    }
]
