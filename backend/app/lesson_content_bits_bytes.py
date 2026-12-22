"""Beginner lesson: bits, bytes, and information units."""

BITS_BYTES_LESSONS = [
    {
        "id": "beginner.computer.bits_bytes.lesson-01",
        "knowledge_point_id": "beginner.computer.bits_bytes",
        "title": "认识位、字节与数据容量",
        "stage": "beginner",
        "difficulty": 1,
        "duration_minutes": 45,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [9],
            "knowledge": "计算机基础：理解 bit、byte 及常见数据容量单位。",
        },
        "status": "published",
        "version": 1,
        "audience": "小学高年级及零基础初学者",
        "prerequisites": [
            "知道计算机使用数字化方式处理信息。",
            "了解计算机由处理器、内存和外部存储等部件组成。",
        ],
        "objectives": [
            "理解 bit（位）是计算机信息表示中的基本单位之一。",
            "知道一个 byte（字节）由 8 个 bit 组成。",
            "能识别 KB、MB、GB、TB 等常见容量单位。",
            "理解十进制单位 KB 与二进制单位 KiB 的区别。",
            "能区分数据容量单位和数据传输速率单位。",
        ],
        "core_idea": "计算机用二进制位表示信息；8 个 bit 组成 1 个 byte。理解容量单位时要注意十进制 KB 与二进制 KiB 的区别，也要把文件大小和网络传输速度区分开。",
        "classroom_exercises": [
            "把 1 byte、8 bit、1 KB、1 MB 按从小到大的顺序排列，并说明它们之间的关系。",
            "比较文件大小 5 MB 与网络速度 5 Mb/s，指出两者为什么不能直接当成相同单位。",
        ],
        "next_lesson": "编译与运行流程：认识源代码、编译器、可执行程序和运行过程。",
        "sections": [
            {
                "heading": "一、计算机为什么使用二进制",
                "paragraphs": [
                    "计算机内部的电子电路适合用两种稳定状态表示信息。我们通常把这两种状态抽象成 0 和 1，这就是二进制表示的基础。",
                    "二进制中的每一个 0 或 1 称为一个二进制位，英文是 bit，常用小写字母 b 表示。一个 bit 只有两种可能状态：0 或 1。",
                    "单独一个 bit 能表示的信息很少，多个 bit 组合起来就能表示更多不同情况。例如，2 个 bit 可以组成 00、01、10、11 四种组合。",
                ],
                "code": "",
            },
            {
                "heading": "二、字节 byte：8 个 bit",
                "paragraphs": [
                    "字节英文是 byte，常用大写字母 B 表示。一个 byte 等于 8 个 bit，也就是 1 B = 8 bit。",
                    "bit 和 byte 的大小写不能混淆：b 通常表示 bit，B 通常表示 byte。文件大小常用 B、KB、MB、GB 等表示；网络传输速率常见 bit/s 或 b/s。",
                    "多个字节可以组合起来保存字符、数字和其他数据。计算机中的文字、图片、声音和视频，最终都需要用某种编码方式表示为二进制数据。",
                ],
                "code": "",
            },
            {
                "heading": "三、常见的数据容量单位",
                "paragraphs": [
                    "日常常见的容量单位包括 KB、MB、GB 和 TB。它们通常用于描述文件、存储设备或内存的容量。",
                    "按照国际单位制的十进制定义，1 KB = 1000 B，1 MB = 1000 KB，1 GB = 1000 MB，1 TB = 1000 GB。",
                    "计算机领域还常见二进制单位 KiB、MiB、GiB 和 TiB：1 KiB = 1024 B，1 MiB = 1024 KiB，1 GiB = 1024 MiB，1 TiB = 1024 GiB。",
                    "一些旧教材、软件界面或日常表达会把 1024 B 简写成 1 KB。遇到容量换算题时，要先看清题目采用的是十进制单位还是二进制单位，不要混用。",
                ],
                "code": "",
            },
            {
                "heading": "四、文件大小与网络速度",
                "paragraphs": [
                    "文件大小描述一份数据占用多少存储空间，常用 B、KB、MB、GB 表示。比如一张照片可能占用几 MB。",
                    "网络传输速率描述单位时间内传输多少数据，常用 bit/s 表示，也会使用 Kbit/s、Mbit/s 或 Gbit/s。注意这里的 b 是小写，表示 bit。",
                    "如果只做单位换算，1 byte = 8 bit。因此，理论上 8 Mbit/s 对应 1 MB/s 的数据量级；实际下载速度还会受到协议开销、网络状况和设备性能等因素影响。",
                ],
                "code": "",
            },
            {
                "heading": "五、用单位理解计算机设备",
                "paragraphs": [
                    "购买存储设备时，容量可能以 GB 或 TB 标注；查看文件属性时，文件大小可能以 KB 或 MB 显示；查看网络服务时，速度可能以 Mbit/s 显示。",
                    "比较这些数字前，先确认它们描述的是容量还是速率，再统一单位。数字看起来相同，不代表它们表示同一种量。",
                    "学习 C++ 时，数据类型也有表示范围。例如 int 和 long long 能保存的整数范围不同。位和字节帮助我们理解数据如何表示，但不能仅凭“一个变量占几个字节”就忽略语言标准、编译环境和具体类型的规则。",
                ],
                "code": "",
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把 bit 和 byte 当成同一个单位。",
                "why": "bit 是位，byte 是字节，1 byte 等于 8 bit。",
                "fix": "记住小写 b 常表示 bit，大写 B 常表示 byte。",
            },
            {
                "mistake": "认为 1 KB 在所有场景中都严格等于 1024 B。",
                "why": "十进制 KB 等于 1000 B；二进制 KiB 才等于 1024 B。日常软件可能沿用旧式写法。",
                "fix": "看清题目使用 KB 还是 KiB，并确认采用的换算规则。",
            },
            {
                "mistake": "把文件大小和网络传输速度直接比较。",
                "why": "文件大小是数据容量，网络速度是单位时间内的数据传输量。",
                "fix": "先确认量的类型，再统一 bit、byte 和时间单位。",
            },
            {
                "mistake": "认为图片、声音和文字不是二进制数据。",
                "why": "各种数字信息都需要通过编码方式表示为计算机能够处理的数据。",
                "fix": "理解不同信息有不同编码方法，但最终都能转换成二进制表示。",
            },
            {
                "mistake": "把容量单位换算中的理论值当成实际下载速度。",
                "why": "真实网络传输还存在协议开销、信号质量和设备性能等影响。",
                "fix": "先做单位换算，再把理论结果与实际网络情况区分开。",
            },
        ],
        "exercises": [
            {
                "id": "bits-bytes-ex1",
                "level": "基础",
                "prompt": "1 byte 等于多少 bit？",
                "input": "",
                "output": "8 bit",
                "hint": "一个字节由 8 个二进制位组成。",
            },
            {
                "id": "bits-bytes-ex2",
                "level": "基础",
                "prompt": "按照十进制单位，1 MB 等于多少 KB？",
                "input": "",
                "output": "1000 KB",
                "hint": "本题明确采用国际单位制的十进制定义。",
            },
            {
                "id": "bits-bytes-ex3",
                "level": "提高一点",
                "prompt": "某网络的理论传输速率是 24 Mbit/s，忽略传输开销时，大约相当于多少 MB/s？",
                "input": "",
                "output": "3 MB/s",
                "hint": "先用 8 bit = 1 byte 把 bit 换成 byte。",
            },
        ],
        "summary": [
            "bit（位）是二进制信息表示的基本单位之一。",
            "byte（字节）由 8 个 bit 组成，1 B = 8 bit。",
            "十进制 1 KB = 1000 B，二进制 1 KiB = 1024 B。",
            "文件大小常用 B、KB、MB、GB 表示，网络速率常用 bit/s 表示。",
            "单位换算前要确认描述的是数据容量还是数据传输速率。",
        ],
        "mastery_check": [
            "我能说出 bit 和 byte 的区别。",
            "我知道 1 byte 等于 8 bit。",
            "我能区分 KB 与 KiB 的换算方式。",
            "我能识别 MB、GB 和 TB 等容量单位。",
            "我能区分文件大小和网络传输速率。",
            "我能完成简单的 bit 与 byte 换算。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课为计算机基础概念课，不绑定洛谷编程题。讲授 KB 与 KiB 时应明确单位体系，避免把十进制和二进制换算混在一起。",
    }
]
