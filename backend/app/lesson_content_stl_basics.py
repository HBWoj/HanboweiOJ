"""Beginner lesson on common C++ standard library tools."""

STL_BASICS_LESSONS = [
    {
        "id": "beginner.cpp.stl_basics.lesson-01",
        "knowledge_point_id": "beginner.cpp.stl_basics",
        "title": "常用 STL 工具：min、max、swap 和 sort",
        "stage": "beginner",
        "difficulty": 3,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [12],
            "knowledge": "认识 min、max、swap、sort 等常用工具。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用一维数组和循环。",
            "理解函数调用和参数。",
            "知道头文件用于提供标准库功能。",
        ],
        "objectives": [
            "理解标准库提供了可重复使用的常用工具函数。",
            "能包含合适头文件并使用 std 命名空间中的函数。",
            "能使用 min 和 max 求两个值中的较小值或较大值。",
            "能使用 swap 交换两个变量的值。",
            "能使用 sort 对数组区间进行升序排序。",
            "理解 sort 的左闭右开区间边界。",
            "能根据数据范围和题目要求选择合适工具。",
        ],
        "core_idea": "C++ 标准库提供了许多经过实现和测试的通用工具。正确包含头文件并理解函数参数，就能减少重复造轮子，让程序更简洁。",
        "classroom_exercises": [
            "输入两个整数，分别使用 min 和 max 输出较小值与较大值。",
            "输入 n 个整数，使用 sort 排序后输出，并检查数组区间边界。",
        ],
        "next_lesson": "基础 STL 容器：认识 vector、stack、queue 等容器的用途和基本操作。",
        "sections": [
            {
                "heading": "一、标准库工具是什么",
                "paragraphs": [
                    "C++ 标准库提供了很多常用功能，例如求最小值、交换变量、排序等。它们是已经实现好的函数，可以直接调用。",
                    "使用标准库功能时，要包含对应头文件，并使用正确的命名空间。min、max、swap 和 sort 常见于 <algorithm>；有些工具也可能由其他头文件提供。",
                    "使用工具函数之前，要先理解它需要哪些参数、返回什么结果，以及它会不会修改传入的数据。",
                ],
            },
            {
                "heading": "二、min 和 max：比较两个值",
                "paragraphs": [
                    "std::min(a, b) 返回两个值中较小的一个；std::max(a, b) 返回两个值中较大的一个。",
                    "它们返回的是结果值，不会自动修改 a 或 b。若要保存结果，可以赋值给另一个变量。",
                    "如果两个值相等，min 和 max 的结果也就是这个相同的值。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n\nint main() {\n    int a = 7;\n    int b = 12;\n    std::cout << std::min(a, b) << '\\n';\n    std::cout << std::max(a, b) << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "7\n12",
            },
            {
                "heading": "三、swap：交换两个变量",
                "paragraphs": [
                    "std::swap(a, b) 可以交换两个变量的值。调用后，a 保存原来 b 的值，b 保存原来 a 的值。",
                    "swap 常用于排序、调整变量顺序等任务。使用前包含 <algorithm>，并确保两个参数类型兼容。",
                    "交换操作会修改传入对象本身，与 min 和 max 只返回比较结果不同。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n\nint main() {\n    int a = 3;\n    int b = 9;\n    std::swap(a, b);\n    std::cout << a << ' ' << b << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "9 3",
            },
            {
                "heading": "四、sort：对数组区间排序",
                "paragraphs": [
                    "std::sort(first, last) 可以对指定区间进行升序排序。对于普通数组，常见写法是 std::sort(a, a + n);。",
                    "这里的区间是左闭右开：包含 a 指向的第一个元素，但不包含 a+n 指向的位置。因此 a 到 a+n 正好表示数组的 n 个元素。",
                    "sort 会直接修改数组元素的顺序。排序后，最小值在前面，最大值在后面。使用前包含 <algorithm>。",
                ],
                "code": "#include <algorithm>\n#include <iostream>\n\nint main() {\n    int a[5] = {5, 2, 4, 1, 3};\n    std::sort(a, a + 5); // 排序下标 0 到 4 的元素\n    for (int i = 0; i < 5; ++i) {\n        std::cout << a[i] << ' ';\n    }\n    std::cout << '\\n';\n    return 0;\n}",
                "input": "",
                "output": "1 2 3 4 5",
            },
            {
                "heading": "五、工具函数的使用边界",
                "paragraphs": [
                    "调用函数时要确认参数类型、数量和范围正确。例如 sort 的结束位置必须对应合法区间，不能超过数组末尾。",
                    "sort 默认按升序排列。若题目要求降序或自定义规则，需要进一步学习比较器；本课先掌握默认升序。",
                    "标准库工具能减少重复代码，但不能代替读题和算法分析。使用前仍要确认题目允许的数据范围、排序需求和复杂度要求。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "使用 min、max、swap 或 sort 却没有包含 <algorithm>。",
                "why": "编译器需要通过头文件获得标准库函数的声明。",
                "fix": "使用这些工具时包含 #include <algorithm>。",
            },
            {
                "mistake": "把 min 或 max 当成会修改原变量的函数。",
                "why": "它们返回比较结果，不会自动交换或修改参数。",
                "fix": "把返回值赋给变量；需要交换时使用 swap。",
            },
            {
                "mistake": "认为 swap 只返回交换结果，不会改变变量。",
                "why": "swap 会直接交换两个对象的值。",
                "fix": "调用后检查原变量，确认它们保存的值已经互换。",
            },
            {
                "mistake": "把 sort 的结束位置写成最后一个元素地址。",
                "why": "sort 使用左闭右开区间，第二个参数是不包含的结束位置。",
                "fix": "长度为 n 的数组使用 std::sort(a, a + n)。",
            },
            {
                "mistake": "排序区间长度与实际元素数量不一致。",
                "why": "区间写错会遗漏元素或访问数组之外的位置。",
                "fix": "先确定 n，再检查起点 a 和终点 a+n 是否对应所需元素范围。",
            },
            {
                "mistake": "以为 sort 默认是降序。",
                "why": "默认排序结果是升序。",
                "fix": "题目需要降序时再学习比较器或使用其他明确方法。",
            },
            {
                "mistake": "认为会使用 sort 就不需要理解排序和数据范围。",
                "why": "工具函数仍然有复杂度和适用条件，题目可能需要不同算法。",
                "fix": "结合数据范围、题目要求和算法目标选择工具。",
            },
        ],
        "exercises": [
            {
                "id": "stl-basics-ex1",
                "level": "基础",
                "prompt": "输入两个整数 a、b，使用 min 和 max 分别输出较小值和较大值。",
                "input": "8 3",
                "output": "3 8",
                "hint": "分别调用 std::min(a,b) 和 std::max(a,b)。",
            },
            {
                "id": "stl-basics-ex2",
                "level": "基础",
                "prompt": "定义 a=4、b=11，使用 swap 交换后输出 a 和 b。",
                "input": "",
                "output": "11 4",
                "hint": "std::swap(a,b) 会修改两个变量。",
            },
            {
                "id": "stl-basics-ex3",
                "level": "提高一点",
                "prompt": "输入 n（1<=n<=100）和 n 个整数，使用 sort 按升序输出。",
                "input": "5 7 2 9 1 4",
                "output": "1 2 4 7 9",
                "hint": "使用 std::sort(a, a+n)，注意右端点不包含在排序区间内。",
            },
        ],
        "summary": [
            "标准库提供了常见工具函数，使用前要包含正确头文件。",
            "std::min 和 std::max 返回两个值中的较小值或较大值。",
            "std::swap 会交换两个变量的值。",
            "std::sort 可以对数组指定区间进行升序排序。",
            "sort 使用左闭右开区间，长度为 n 的数组常写 a 到 a+n。",
            "使用工具函数仍然要检查数据范围、参数和算法需求。",
        ],
        "mastery_check": [
            "我知道标准库工具函数能帮助完成常见操作。",
            "我能使用 std::min 和 std::max。",
            "我能使用 std::swap 交换两个变量。",
            "我能使用 std::sort 对数组排序。",
            "我知道 sort 的结束位置不包含在排序范围内。",
            "我知道 sort 默认按升序排列。",
            "我会检查工具函数的参数和题目数据范围。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课只覆盖大纲列出的 min、max、swap、sort 等基础工具，不提前展开 vector、stack、queue 等容器；容器内容放在下一知识点。洛谷题号待核验。",
    }
]
