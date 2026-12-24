"""Intermediate lesson: vectors, matrices, and their basic operations."""

INTERMEDIATE_LINEAR_ALGEBRA_LESSONS = [
    {
        "id": "intermediate.math.linear_algebra.lesson-01",
        "knowledge_point_id": "intermediate.math.linear_algebra",
        "title": "线性代数基础：向量、矩阵及其基本运算",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 180,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [24],
            "knowledge": "认识向量、矩阵及其基本运算。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握 C++ 数组、循环、函数和基础数学运算的提高级学习者",
        "prerequisites": [
            "能使用一维数组或 vector 保存一组同类型数据。",
            "能使用二维数组或 vector<vector<T>> 表示表格数据。",
            "理解循环嵌套、下标和函数参数传递。",
            "能进行整数乘法、加法，并根据数据范围选择 long long。",
        ],
        "objectives": [
            "准确区分标量、向量和矩阵，并能解释它们在程序中的数据表示。",
            "理解向量维数、分量、相等、数乘和向量加法的定义与适用条件。",
            "能计算两个等维向量的点积，并理解点积的逐项乘积求和形式。",
            "理解矩阵的行、列、元素下标和 m×n 维度约定。",
            "能进行同型矩阵加法、数乘和转置，并正确处理维度。",
            "掌握矩阵乘法的维度匹配规则、计算公式和非交换性。",
            "能使用 C++17 完成向量点积、矩阵运算和矩阵乘向量的程序实现。",
            "能分析基本向量和矩阵运算的时间复杂度、空间复杂度与整数溢出风险。",
        ],
        "core_idea": "线性代数把一组数组织成向量或矩阵，并通过有明确维度规则的运算描述数据之间的关系。编程时，最重要的是先确认对象的维度，再按定义逐项计算；尤其是矩阵乘法，左矩阵的列数必须等于右矩阵的行数，结果矩阵的行列数由两侧外部维度决定。",
        "classroom_exercises": [
            "给出两个三维向量，逐项计算向量和、数乘结果和点积，并解释为什么不同维数的向量不能直接相加。",
            "给出一个 2×3 矩阵，指出每个元素的行列下标，写出转置后的 3×2 矩阵。",
            "用 2×3 矩阵乘 3×2 矩阵，手工计算结果的四个元素，并检查维度。",
        ],
        "previous_lesson_id": "intermediate.algorithm.dp_optimization.lesson-01",
        "next_lesson": "概率论基础：概率、期望、方差与贝叶斯公式。",
        "sections": [
            {
                "heading": "一、标量、向量与矩阵：从一个数到一组数",
                "paragraphs": [
                    "标量是单独的数，例如温度 23、长度 12 或变量 x。向量是一组按顺序排列的数，可以理解为有维数的有序列表；例如三维向量 (2,-1,4) 有三个分量。矩阵是按行和列排列的数表，例如 2 行 3 列的矩阵有 6 个元素。",
                    "在 C++ 中，标量通常由 int、long long 或 double 表示；向量可以用 vector<T> 表示；矩阵可以用 vector<vector<T>> 或固定大小的二维数组表示。数据结构只是存储形式，数学对象的维度和运算规则仍需要程序员明确维护。",
                    "矩阵的维度写作 m×n，先写行数 m，再写列数 n。元素 a[i][j] 表示第 i 行、第 j 列的元素。数学教材常从 1 开始编号，C++ 下标通常从 0 开始，写程序时必须明确这一区别。",
                    "不要把“向量有三个分量”和“矩阵有三行”混为一谈。向量是一维有序数据；矩阵是二维行列数据。矩阵的一行或一列可以看成向量，但它们的形状和运算条件仍要区分。",
                ],
            },
            {
                "heading": "二、向量的基本运算：相加、数乘与点积",
                "paragraphs": [
                    "两个向量只有维数相同才能相加。若 a=(a1,...,an)，b=(b1,...,bn)，则 a+b=(a1+b1,...,an+bn)。相加是对应分量分别相加，不是把两个数组首尾拼接。",
                    "向量与标量相乘称为数乘。若标量 k 与向量 a=(a1,...,an)，则 ka=(ka1,...,kan)。数乘不会改变向量的分量个数，只改变每个分量的数值。",
                    "两个等维向量的点积是一个标量：a·b=a1b1+a2b2+...+anbn。它不是向量，结果是逐项相乘后求和。点积常用于加权求和、相似度计算和几何计算。",
                    "若向量长度为 n，向量加法和数乘需要 O(n) 时间；点积也需要 O(n) 时间。逐项处理时可以只用一个累加变量，因此额外空间为 O(1)，不包括输入向量本身。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int n;
    std::cin >> n;
    std::vector<long long> a(n), b(n);
    for (int i = 0; i < n; ++i) {
        std::cin >> a[i];
    }
    for (int i = 0; i < n; ++i) {
        std::cin >> b[i];
    }

    long long dot = 0;
    for (int i = 0; i < n; ++i) {
        dot += a[i] * b[i];
    }
    std::cout << dot << '\\n';
    return 0;
}""",
                "input": "3\n1 2 3\n4 5 6",
                "output": "32",
            },
            {
                "heading": "三、矩阵的形状、相等与转置",
                "paragraphs": [
                    "m×n 矩阵有 m 行、n 列，共 mn 个元素。两个矩阵相等，必须行数和列数都相同，并且对应位置的元素全部相等。仅仅元素总数相同并不足以说明矩阵相等。",
                    "矩阵转置是把行和列互换。若 A 是 m×n 矩阵，则转置矩阵 A^T 是 n×m 矩阵，满足 (A^T)[j][i]=A[i][j]。转置不会改变元素，只改变它们所在的行列位置。",
                    "用 vector<vector<long long>> 表示矩阵时，先读取行数和列数，再建立相应大小的二维容器。不要把行列数写反；访问前要保证行下标和列下标都在有效范围内。",
                    "转置一个 m×n 矩阵需要访问每个元素一次，时间复杂度 O(mn)；若创建新矩阵，额外空间复杂度也是 O(mn)。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int rows, cols;
    std::cin >> rows >> cols;
    std::vector<std::vector<long long>> a(
        rows, std::vector<long long>(cols)
    );
    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            std::cin >> a[i][j];
        }
    }

    for (int j = 0; j < cols; ++j) {
        for (int i = 0; i < rows; ++i) {
            if (i > 0) std::cout << ' ';
            std::cout << a[i][j];
        }
        std::cout << '\\n';
    }
    return 0;
}""",
                "input": "2 3\n1 2 3\n4 5 6",
                "output": "1 4\n2 5\n3 6",
            },
            {
                "heading": "四、矩阵加法与数乘",
                "paragraphs": [
                    "两个矩阵只有形状完全相同才能相加。若 A、B 都是 m×n 矩阵，则 C=A+B 也是 m×n 矩阵，并且 C[i][j]=A[i][j]+B[i][j]。矩阵加法仍然是对应位置逐项相加。",
                    "矩阵数乘是用一个标量乘矩阵的每个元素。若 C=kA，则 C[i][j]=k*A[i][j]，矩阵行数和列数都不变。",
                    "加法和数乘都需要访问每个元素一次，因此时间复杂度为 O(mn)。若结果保存在新矩阵中，额外空间为 O(mn)；若允许覆盖原矩阵，可以减少额外空间，但必须确认原数据之后不再需要。",
                    "本节程序计算两个同型矩阵的和。输入格式先给出行数和列数，再给出两个矩阵。题目约束保证行数、列数为正，且元素和可以由 long long 表示。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int rows, cols;
    std::cin >> rows >> cols;
    std::vector<std::vector<long long>> a(
        rows, std::vector<long long>(cols)
    );
    std::vector<std::vector<long long>> b(
        rows, std::vector<long long>(cols)
    );

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            std::cin >> a[i][j];
        }
    }
    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            std::cin >> b[i][j];
        }
    }

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            if (j > 0) std::cout << ' ';
            std::cout << a[i][j] + b[i][j];
        }
        std::cout << '\\n';
    }
    return 0;
}""",
                "input": "2 2\n1 2\n3 4\n5 6\n7 8",
                "output": "6 8\n10 12",
            },
            {
                "heading": "五、矩阵乘法：先检查维度，再计算元素",
                "paragraphs": [
                    "矩阵乘法的维度规则与矩阵加法不同。若 A 是 m×n 矩阵，B 是 n×p 矩阵，则 AB 有定义，结果 C 是 m×p 矩阵。左矩阵的列数必须等于右矩阵的行数；结果矩阵的行数取左矩阵的行数，列数取右矩阵的列数。",
                    "结果元素由 A 的第 i 行与 B 的第 j 列做点积得到：C[i][j]=Σ(k=0 到 n-1) A[i][k]*B[k][j]。因此每个结果位置都需要进行 n 次乘法累加。",
                    "朴素三重循环的时间复杂度是 O(mnp)，结果矩阵需要 O(mp) 空间。对于方阵 n×n，朴素乘法时间复杂度为 O(n^3)。初学时应先掌握定义和循环下标，再学习更复杂的矩阵乘法优化。",
                    "矩阵乘法通常不满足交换律：AB 不一定等于 BA，甚至 BA 可能没有定义。例如 2×3 矩阵可以乘 3×2 矩阵得到 2×2 矩阵，但反向相乘得到的是 3×3 矩阵。",
                    "程序的三个循环分别枚举结果行 i、结果列 j 和公共维度 k。最常见的错误是把 B[k][j] 写成 B[j][k]，或误以为结果矩阵仍与 A 同形。建议用 2×3 乘 3×2 的小矩阵手算一次。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int rows, common, cols;
    std::cin >> rows >> common >> cols;

    std::vector<std::vector<long long>> a(
        rows, std::vector<long long>(common)
    );
    std::vector<std::vector<long long>> b(
        common, std::vector<long long>(cols)
    );
    for (int i = 0; i < rows; ++i) {
        for (int k = 0; k < common; ++k) {
            std::cin >> a[i][k];
        }
    }
    for (int k = 0; k < common; ++k) {
        for (int j = 0; j < cols; ++j) {
            std::cin >> b[k][j];
        }
    }

    std::vector<std::vector<long long>> c(
        rows, std::vector<long long>(cols, 0)
    );
    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            for (int k = 0; k < common; ++k) {
                c[i][j] += a[i][k] * b[k][j];
            }
        }
    }

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            if (j > 0) std::cout << ' ';
            std::cout << c[i][j];
        }
        std::cout << '\\n';
    }
    return 0;
}""",
                "input": "2 3 2\n1 2 3\n4 5 6\n7 8\n9 10\n11 12",
                "output": "58 64\n139 154",
            },
            {
                "heading": "六、单位矩阵与矩阵乘向量",
                "paragraphs": [
                    "n 阶单位矩阵 I 是 n×n 方阵，主对角线元素为 1，其余元素为 0。它在矩阵乘法中类似普通乘法里的数字 1：在维度匹配时，AI=IA=A。",
                    "若 A 是 m×n 矩阵，x 是 n 维列向量，则 Ax 是 m 维向量。第 i 个结果分量等于 A 的第 i 行与 x 做点积。这可以看成矩阵乘法的一个特例。",
                    "矩阵乘向量常用于把一组输入按固定系数进行线性组合。例如多个指标按权重求综合结果，可以把权重写成向量，把不同对象的指标组织成矩阵，再进行乘法。",
                    "计算 Ax 的时间复杂度为 O(mn)，结果包含 m 个分量。要特别留意向量长度必须等于矩阵列数，而不是矩阵行数。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int rows, cols;
    std::cin >> rows >> cols;
    std::vector<std::vector<long long>> a(
        rows, std::vector<long long>(cols)
    );
    std::vector<long long> x(cols);
    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            std::cin >> a[i][j];
        }
    }
    for (int j = 0; j < cols; ++j) {
        std::cin >> x[j];
    }

    for (int i = 0; i < rows; ++i) {
        long long value = 0;
        for (int j = 0; j < cols; ++j) {
            value += a[i][j] * x[j];
        }
        if (i > 0) std::cout << ' ';
        std::cout << value;
    }
    std::cout << '\\n';
    return 0;
}""",
                "input": "2 3\n1 2 3\n4 5 6\n1 0 -1",
                "output": "-2 -2",
            },
            {
                "heading": "七、把数学定义转化为可靠程序",
                "paragraphs": [
                    "写向量或矩阵程序时，先写出每个对象的维度，再确定循环范围。矩阵乘法可以先在纸上标注 A(m×n)、B(n×p)、C(m×p)，之后再写 i、j、k 三层循环。",
                    "输入数据必须符合题目给出的维度和数值范围。若题目没有保证维度合法，程序应先检查维度再分配容器；若竞赛题明确保证合法，则应在解题说明中写清约束，不要把未经验证的输入当作安全前提。",
                    "选择整数类型时，要估算乘积和累加的上界。即使每个元素都能放进 int，两个元素的乘积或很多项的和也可能超出 int；本课示例使用 long long，但仍要求题目约束保证最终结果不超出 long long。",
                    "复杂度分析要对应循环次数：逐元素处理矩阵是 O(mn)，矩阵乘法是 O(mnp)，矩阵乘向量是 O(mn)。除了时间，还要估算矩阵存储空间，避免在维度较大时建立不必要的副本。",
                ],
            },
            {
                "heading": "八、总结：维度规则是线性代数编程的第一道检查",
                "paragraphs": [
                    "向量是有序分量集合；矩阵是按行列组织的数据。向量加法要求维数相同，矩阵加法要求形状相同，数乘不会改变维度。",
                    "点积把两个等维向量变成一个标量；矩阵乘法把 m×n 与 n×p 矩阵变成 m×p 矩阵；矩阵乘向量是矩阵乘法的特例。",
                    "矩阵转置交换行列，单位矩阵在乘法中起到恒等作用。矩阵乘法一般不满足交换律，不能随意调换左右顺序。",
                    "程序实现应按数学定义组织下标，先检查维度，再分析复杂度和数值范围。每写完一个运算，都要用非方阵小样例验证结果形状和元素。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把向量加法写成拼接两个数组。",
                "why": "向量加法定义为相同位置的分量相加，要求两个向量维数相同。",
                "fix": "逐项计算 a[i]+b[i]，并在运算前确认长度相同。",
            },
            {
                "mistake": "把点积结果当作一个向量。",
                "why": "点积是逐项乘积之和，最终只有一个数值。",
                "fix": "使用一个累加变量保存 Σa[i]*b[i]。",
            },
            {
                "mistake": "把矩阵的行数和列数记反。",
                "why": "矩阵维度按行数×列数书写，a[i][j] 的两个下标含义不同。",
                "fix": "先在纸上标注 m 行、n 列，再按 i<m、j<n 编写循环。",
            },
            {
                "mistake": "认为矩阵加法只要求元素总数相同。",
                "why": "矩阵加法要求行数和列数分别相同，形状必须一致。",
                "fix": "比较 rows 和 cols 两个维度，不能只比较 rows*cols。",
            },
            {
                "mistake": "矩阵乘法时只检查两个矩阵元素个数。",
                "why": "乘法要求左矩阵列数等于右矩阵行数。",
                "fix": "写出 A(m×n)、B(n×p)，结果必为 C(m×p)。",
            },
            {
                "mistake": "把矩阵乘法的 B[k][j] 写成 B[j][k]。",
                "why": "结果元素是 A 第 i 行与 B 第 j 列的点积。",
                "fix": "固定循环 i、j、k，并按 c[i][j]+=a[i][k]*b[k][j] 更新。",
            },
            {
                "mistake": "认为 AB 一定等于 BA。",
                "why": "矩阵乘法一般不满足交换律，反向乘法还可能因维度不匹配而不存在。",
                "fix": "保留乘法顺序，分别检查 AB 与 BA 的维度和定义。",
            },
            {
                "mistake": "使用 int 保存可能很大的乘积和累加结果。",
                "why": "中间乘积或多项累加可能超过 int 的表示范围。",
                "fix": "根据输入上界估算中间值和最终值，必要时使用 long long 或更大整数类型。",
            },
            {
                "mistake": "只检查输出数值，不检查输出矩阵的行列形状。",
                "why": "转置和矩阵乘法会改变结果维度，形状错误同样说明程序逻辑有误。",
                "fix": "先写出结果矩阵的维度，再验证输出行数和每行元素个数。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-linear-algebra-ex1",
                "level": "基础巩固",
                "prompt": "向量 a=(2,-1,3)，b=(4,5,2)。求 a·b。",
                "input": "",
                "output": "2*4+(-1)*5+3*2=9。",
                "hint": "对应分量相乘后求和，结果是一个标量。",
            },
            {
                "id": "intermediate-linear-algebra-ex2",
                "level": "综合应用",
                "prompt": "矩阵 A 为 2×3，矩阵 B 为 3×2。求 AB 的维度，并说明每个结果元素如何得到。",
                "input": "",
                "output": "AB 是 2×2 矩阵；结果第 i 行第 j 列元素是 A 第 i 行与 B 第 j 列的点积。",
                "hint": "矩阵乘法要求左侧列数等于右侧行数。",
            },
            {
                "id": "intermediate-linear-algebra-ex3",
                "level": "迁移挑战",
                "prompt": "给定 m×n 矩阵 A 和 n 维向量 x，设计 O(mn) 算法计算 Ax，并解释结果为什么有 m 个分量。",
                "input": "",
                "output": "对每一行 i 计算 sum=Σ(j=0..n-1) A[i][j]*x[j]；每行产生一个分量，因此结果是 m 维向量，总时间 O(mn)。",
                "hint": "把矩阵乘向量看成每一行与向量做一次点积。",
            },
        ],
        "summary": [
            "向量是有序分量集合，矩阵是按行和列组织的数据；矩阵维度按行数×列数书写。",
            "向量加法要求维数相同，数乘逐项改变分量，点积逐项相乘后求和并得到标量。",
            "矩阵加法要求形状相同；转置把 m×n 变成 n×m。",
            "矩阵乘法要求左矩阵列数等于右矩阵行数，m×n 乘 n×p 得到 m×p。",
            "矩阵乘法一般不满足交换律；单位矩阵在维度匹配时起恒等作用。",
            "矩阵乘向量是矩阵乘法的特例，m×n 矩阵乘 n 维向量得到 m 维向量。",
            "编程时先检查维度，再按定义安排下标，最后分析复杂度和整数范围。",
        ],
        "mastery_check": [
            "我能区分标量、向量和矩阵，并说出它们在 C++ 中的常见表示方式。",
            "我能解释向量维数、分量和向量加法的维度条件。",
            "我能计算向量数乘和点积，并说明点积结果是标量。",
            "我能根据 m×n 的写法说出矩阵行数、列数和元素下标含义。",
            "我能完成矩阵转置，并正确写出转置后的维度。",
            "我能判断两个矩阵是否可以相加。",
            "我能判断两个矩阵是否可以相乘，并写出结果矩阵维度。",
            "我能解释矩阵乘法为什么一般不满足交换律。",
            "我能写出矩阵乘向量的三层或双层循环，并分析 O(mn) 复杂度。",
            "我能根据输入范围选择整数类型，避免乘积和累加溢出。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课限定在线性代数的基础对象与基本运算：向量、点积、矩阵形状、转置、加法、数乘、乘法、单位矩阵和矩阵乘向量。不提前引入行列式、特征值或高斯消元，以免超出本知识点的基础目标。洛谷映射尚未逐题核验，保持空映射。",
    }
]
