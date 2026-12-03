"""Beginner lesson on file input and output."""

FILE_IO_LESSONS = [
    {
        "id": "beginner.cpp.files.lesson-01",
        "knowledge_point_id": "beginner.cpp.files",
        "title": "文件读写：让程序从文件读取和保存数据",
        "stage": "beginner",
        "difficulty": 2,
        "duration_minutes": 55,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [11],
            "knowledge": "了解文本文件、二进制文件及基本读写操作。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "会使用 cin、cout 和 string。",
            "理解输入、输出和文件路径的基本概念。",
            "会使用 if 判断操作是否成功。",
        ],
        "objectives": [
            "理解标准输入输出与文件输入输出的区别。",
            "认识 ifstream、ofstream 和 fstream 的基本用途。",
            "能打开文本文件并读取数据。",
            "能创建文件并写入文本内容。",
            "能检查文件是否成功打开。",
            "理解文件读写模式和关闭文件的基本要求。",
            "知道在线评测题目要求标准输入输出时不能擅自改成文件读写。",
        ],
        "core_idea": "文件输入输出让程序可以从磁盘文件读取数据或把结果保存到文件。使用文件流时，要选择正确的打开方式、检查是否成功，并按题目要求决定是否使用文件。",
        "classroom_exercises": [
            "从 input.txt 读取两个整数，计算它们的和并输出到屏幕。",
            "把一段文字写入 output.txt，关闭后重新打开并读取验证。",
        ],
        "next_lesson": "常用 STL 工具：认识 min、max、swap、sort 等常见工具函数。",
        "sections": [
            {
                "heading": "一、标准输入输出与文件输入输出",
                "paragraphs": [
                    "前面使用 cin 和 cout 进行标准输入输出。数据通常来自键盘或在线评测系统，结果输出到屏幕或评测系统。",
                    "文件输入输出则让程序从指定文件读取数据，或把结果写入指定文件。文件可以保存下来，供以后再次使用。",
                    "信息学竞赛题目如果明确要求使用标准输入输出，就继续使用 cin 和 cout；不要自行添加文件读写，否则可能无法通过评测。",
                ],
            },
            {
                "heading": "二、使用 ifstream 读取文件",
                "paragraphs": [
                    "ifstream 是输入文件流类型，需要包含头文件 <fstream>。可以通过文件名创建 std::ifstream 对象，再像 cin 一样使用 >> 读取数据。",
                    "文件可能不存在、路径错误或没有读取权限，因此打开后要检查 if (fin.is_open()) 或 if (fin)。",
                    "读取结束后可以关闭文件。局部文件流对象在离开作用域时也会自动关闭，但显式 close 有助于表达程序意图。",
                ],
                "code": "#include <fstream>\n#include <iostream>\n\nint main() {\n    const char filename[] = {'i','n','p','u','t','.','t','x','t','\\0'};\n    std::ifstream fin(filename);\n    if (!fin.is_open()) {\n        return 0;\n    }\n    int a, b;\n    fin >> a >> b;\n    fin.close();\n    std::cout << a + b << '\\n';\n    return 0;\n}",
                "runtime_check": False,
                "input": "input.txt 内容：3 5",
                "output": "8",
            },
            {
                "heading": "三、使用 ofstream 写入文件",
                "paragraphs": [
                    "ofstream 是输出文件流类型，也需要包含 <fstream>。打开文件后可以使用 << 写入内容，写法与 cout 类似。",
                    "默认打开输出文件时，通常会创建文件；如果文件已存在，默认行为可能会截断原内容。若要追加内容，可以使用 std::ios::app 模式。",
                    "写入完成后关闭文件，确保缓冲区中的内容得到刷新并释放文件资源。",
                ],
                "code": "#include <fstream>\n\nint main() {\n    const char filename[] = {'o','u','t','p','u','t','.','t','x','t','\\0'};\n    std::ofstream fout(filename);\n    if (!fout.is_open()) {\n        return 0;\n    }\n    fout.put('H');\n    fout.put('i');\n    fout.put('\\n');\n    fout.close();\n    return 0;\n}",
                "runtime_check": False,
                "input": "",
                "output": "output.txt 中写入一行：Hi",
            },
            {
                "heading": "四、读取整行和追加写入",
                "paragraphs": [
                    "文件流也可以配合 std::getline 读取整行文本。读取单词可以使用 >>，读取包含空格的整行可以使用 getline。",
                    "如果希望保留原文件内容并在末尾添加新内容，可以使用 std::ofstream 并指定 std::ios::app 模式。",
                    "打开模式要符合任务要求。读写前检查文件是否成功打开，不能假设文件一定存在或一定可写。",
                ],
                "code": "#include <fstream>\n#include <string>\n\nint main() {\n    const char inputName[] = {'i','n','p','u','t','.','t','x','t','\\0'};\n    std::ifstream fin(inputName);\n    if (!fin) {\n        return 0;\n    }\n    std::string line;\n    while (std::getline(fin, line)) {\n        // 逐行读取，实际处理可写在这里\n    }\n    fin.close();\n\n    const char logName[] = {'l','o','g','.','t','x','t','\\0'};\n    std::ofstream fout(logName, std::ios::app);\n    if (fout) {\n        fout.put('R');\n        fout.put('\\n');\n    }\n    return 0;\n}",
                "runtime_check": False,
                "input": "input.txt 中包含若干行文字",
                "output": "逐行读取 input.txt，并向 log.txt 追加一行记录",
            },
            {
                "heading": "五、文本文件与二进制文件",
                "paragraphs": [
                    "文本文件通常保存可读字符，例如数字、字母和换行符；二进制文件保存按字节组织的数据，不一定能直接用文本编辑器读懂。",
                    "初学阶段先掌握文本文件读写。二进制读写需要理解数据布局、字节数和对象表示，不能把任意对象内存直接当成跨平台通用文件格式。",
                    "无论哪种文件，都要检查打开是否成功、读写状态是否正常，并按照任务要求选择路径和模式。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "忘记包含 <fstream>。",
                "why": "ifstream 和 ofstream 的定义由 fstream 头文件提供。",
                "fix": "使用文件流前写上 #include <fstream>。",
            },
            {
                "mistake": "文件打开失败后仍然继续读取或写入。",
                "why": "文件可能不存在、路径错误或权限不足。",
                "fix": "打开后检查 is_open() 或流状态，失败时停止后续读写。",
            },
            {
                "mistake": "把 ifstream 和 ofstream 的用途弄反。",
                "why": "ifstream 主要用于输入读取，ofstream 主要用于输出写入。",
                "fix": "记住 in 表示输入，out 表示输出。",
            },
            {
                "mistake": "以为 ofstream 默认一定会保留旧文件内容。",
                "why": "默认输出打开模式通常会截断已有文件。",
                "fix": "需要追加时使用 std::ios::app，并确认是否符合需求。",
            },
            {
                "mistake": "需要读取整行时使用 >>。",
                "why": "格式化提取遇到空白字符就会停止。",
                "fix": "读取整行使用 std::getline。",
            },
            {
                "mistake": "忘记检查文件读写状态。",
                "why": "读写过程中也可能遇到错误或提前结束。",
                "fix": "根据任务检查流状态，并处理读取失败的情况。",
            },
            {
                "mistake": "竞赛题要求标准输入输出，却自行使用文件。",
                "why": "评测系统提供的数据通道可能不是本地文件。",
                "fix": "严格遵守题目输入输出要求，只有明确要求文件时才使用文件流。",
            },
        ],
        "exercises": [
            {
                "id": "files-ex1",
                "level": "基础",
                "prompt": "写出 C++ 中用于从文本文件读取数据的标准文件流类型名称。",
                "input": "",
                "output": "std::ifstream",
                "hint": "名称中的 if 表示 input file。",
            },
            {
                "id": "files-ex2",
                "level": "基础",
                "prompt": "写出 C++ 中用于向文本文件写入数据的标准文件流类型名称。",
                "input": "",
                "output": "std::ofstream",
                "hint": "名称中的 of 表示 output file。",
            },
            {
                "id": "files-ex3",
                "level": "提高一点",
                "prompt": "如果需要在文件末尾追加内容，而不是覆盖原有内容，应使用哪个打开模式？",
                "input": "",
                "output": "std::ios::app",
                "hint": "app 是 append 的缩写，表示追加。",
            },
        ],
        "summary": [
            "文件输入输出用于从文件读取数据或向文件保存结果。",
            "ifstream 用于读取文件，ofstream 用于写入文件。",
            "使用文件流前包含 <fstream>，并检查打开是否成功。",
            ">> 读取格式化数据，getline 读取整行。",
            "默认输出模式可能截断旧文件，追加写入使用 std::ios::app。",
            "文本文件可读，二进制文件按字节保存数据。",
            "在线评测要求标准输入输出时继续使用 cin 和 cout。",
        ],
        "mastery_check": [
            "我能区分标准输入输出和文件输入输出。",
            "我知道 ifstream 和 ofstream 的用途。",
            "我会检查文件是否成功打开。",
            "我能使用 >> 读取文件中的数据。",
            "我能使用 getline 读取文件中的整行文字。",
            "我知道 std::ios::app 用于追加写入。",
            "我会遵守题目规定的输入输出方式。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课讲解基础文本文件读写，不涉及二进制对象序列化。特别提醒：NOI/在线评测题目通常使用标准输入输出，只有题目明确规定时才改用文件流。",
    }
]
