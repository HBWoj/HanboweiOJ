"""Intermediate lesson: vectors, matrices, and basic linear algebra operations."""

INTERMEDIATE_LINEAR_ALGEBRA_LESSONS = [
    {
        "id": "intermediate.math.linear_algebra.lesson-01",
        "knowledge_point_id": "intermediate.math.linear_algebra",
        "title": "线性代数基础：向量、矩阵与基本运算",
        "stage": "intermediate",
        "difficulty": 6,
        "duration_minutes": 150,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [24],
            "knowledge": "线性代数基础：认识向量、矩阵及其基本运算。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握 C++ 数组、vector、循环和基本数学运算的提高级学习者",
        "prerequisites": [
            "能使用一维和二维数组或 std::vector 保存数据。",
            "理解行、列、下标和循环嵌套。",
            "掌握加法、乘法、取模和 long long 的基本使用。",
            "能分析 O(n)、O(nmp) 和 O(n^3 log k) 等复杂度。",
        ],
        "objectives": [
            "理解数学向量是按顺序排列的数值分量，并区分数学向量与 C++ std::vector 容器。",
            "理解矩阵的行数、列数、元素下标和矩阵维度。",
            "能完成向量加法、数乘和点积等基本运算。",
            "能判断矩阵加法和矩阵乘法是否满足维度条件。",
            "能实现矩阵加法与矩阵乘法，并解释乘法的三重循环含义。",
            "理解单位矩阵、转置矩阵和矩阵乘法不满足交换律。",
            "理解矩阵快速幂的二进制分解思想，并将其作为竞赛拓展应用。",
            "能根据数据范围选择 long long、取模方式和合适的算法复杂度。",
        ],
        "core_idea": "向量是一组有顺序的数值分量，矩阵是按行和列组织的数值表。矩阵乘法 A(m×n)·B(n×p) 的结果是 m×p 矩阵，每个元素是 A 的一行与 B 的一列对应相乘后求和。矩阵乘法的维度顺序和运算顺序都很重要；矩阵快速幂利用结合律，把重复乘法从 O(k) 次降为 O(log k) 次。",
        "classroom_exercises": [
            "给两个三维向量，手工计算向量和、数乘和点积，并区分点积结果是标量还是向量。",
            "给出一个 2×3 矩阵和一个 3×2 矩阵，逐项计算乘积矩阵的四个元素。",
            "计算 2×2 单位矩阵的平方，并验证矩阵乘法通常不满足交换律。",
        ],
        "previous_lesson_id": "intermediate.algorithm.dp_optimization.lesson-01",
        "next_lesson": "概率论基础：概率、期望、方差与贝叶斯公式。",
        "sections": [
            {
                "heading": "一、向量：按顺序排列的一组数",
                "paragraphs": [
                    "数学中的向量可以理解为按固定顺序排列的一组数，例如二维向量 (3,4) 和三维向量 (1,2,5)。每个数字叫作一个分量，分量的位置有意义，不能随意交换。",
                    "向量加法要求两个向量维度相同，对应分量分别相加。例如 (1,2,3)+(4,5,6)=(5,7,9)。向量数乘是把每个分量乘以同一个数，例如 2*(1,2,3)=(2,4,6)。",
                    "点积把两个同维向量对应分量相乘后求和，结果是一个数。例如 (1,2,3)·(4,5,6)=1*4+2*5+3*6=32。点积常用于相似度、投影和几何计算。",
                    "C++ 的 std::vector 是动态数组容器，不等同于数学向量。我们可以用 std::vector<long long> 存储数学向量的分量，再按照数学规则实现运算。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int n;
    std::cin >> n;
    std::vector<long long> a(n), b(n);
    for (int i = 0; i < n; ++i) std::cin >> a[i];
    for (int i = 0; i < n; ++i) std::cin >> b[i];

    long long dot_product = 0;
    for (int i = 0; i < n; ++i) {
        if (i > 0) std::cout << ' ';
        std::cout << a[i] + b[i];
        dot_product += a[i] * b[i];
    }
    std::cout << std::endl;
    std::cout << dot_product << std::endl;
    return 0;
}""",
                "input": "3\n1 2 3\n4 5 6",
                "output": "5 7 9\n32",
            },
            {
                "heading": "二、矩阵：按行和列组织的数值表",
                "paragraphs": [
                    "矩阵是按行和列排列的数值表。一个有 m 行、n 列的矩阵称为 m×n 矩阵。元素 A[i][j] 表示第 i 行、第 j 列的元素；本课 C++ 示例使用从 0 开始的下标。",
                    "矩阵的维度必须先说清楚。2×3 矩阵有 2 行 3 列；3×2 矩阵有 3 行 2 列。矩阵的行数和列数不是同一个概念，读入数据时要按题目顺序保存。",
                    "两个同维矩阵可以相加，对应位置元素分别相加。若 A 和 B 都是 m×n 矩阵，则 A+B 仍是 m×n 矩阵。维度不同的矩阵不能直接相加。",
                    "矩阵可以使用二维数组或 vector<vector<long long>> 保存。动态大小矩阵要先明确行列数，再按行列循环读入和访问。",
                ],
            },
            {
                "heading": "三、矩阵乘法：行乘列，再把结果相加",
                "paragraphs": [
                    "矩阵乘法 A·B 有严格的维度条件：若 A 是 m×n，B 必须是 n×p，结果 C 才是 m×p。A 的列数必须等于 B 的行数。",
                    "结果矩阵的元素为 C[i][j]=sum(A[i][k]*B[k][j])，其中 k 从 0 到 n-1。可以理解为 A 的第 i 行与 B 的第 j 列做点积。",
                    "三重循环分别枚举行 i、列 j 和累加下标 k。对于 m×n 与 n×p 矩阵，时间复杂度为 O(mnp)，结果矩阵占 O(mp) 空间。",
                    "矩阵乘法通常不满足交换律，即 A·B 不一定等于 B·A；甚至 A·B 有定义时，B·A 也可能因为维度不匹配而没有定义。",
                ],
                "code": """#include <iostream>
#include <vector>

int main() {
    int rows, middle, cols;
    std::cin >> rows >> middle >> cols;
    std::vector<std::vector<long long>> a(
        rows, std::vector<long long>(middle)
    );
    std::vector<std::vector<long long>> b(
        middle, std::vector<long long>(cols)
    );
    std::vector<std::vector<long long>> c(
        rows, std::vector<long long>(cols, 0)
    );

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < middle; ++j) std::cin >> a[i][j];
    }
    for (int i = 0; i < middle; ++i) {
        for (int j = 0; j < cols; ++j) std::cin >> b[i][j];
    }

    for (int i = 0; i < rows; ++i) {
        for (int k = 0; k < middle; ++k) {
            for (int j = 0; j < cols; ++j) {
                c[i][j] += a[i][k] * b[k][j];
            }
        }
    }

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            if (j > 0) std::cout << ' ';
            std::cout << c[i][j];
        }
        std::cout << std::endl;
    }
    return 0;
}""",
                "input": "2 3 2\n1 2 3\n4 5 6\n7 8\n9 10\n11 12",
                "output": "58 64\n139 154",
            },
            {
                "heading": "四、单位矩阵、转置与矩阵乘法性质",
                "paragraphs": [
                    "单位矩阵 I 的主对角线元素都是 1，其余元素都是 0。对维度合适的矩阵 A，A·I=I·A=A。单位矩阵在矩阵运算中类似普通乘法中的数字 1。",
                    "矩阵转置是把行和列交换，记作 A^T。若 A 是 m×n，A^T 就是 n×m，且 A^T[i][j]=A[j][i]。",
                    "矩阵乘法满足结合律 (A·B)·C=A·(B·C)，也满足对加法的分配律，但通常不满足交换律。矩阵快速幂正是利用结合律重新安排乘法顺序。",
                    "矩阵乘法只有在相邻维度匹配时才有定义。即使数值矩阵相同，维度标签不同也会影响运算是否合法。",
                ],
            },
            {
                "heading": "五、矩阵快速幂：把重复乘法降到对数级",
                "paragraphs": [
                    "若需要计算 A^k，直接连续乘 k 次需要 O(k) 次矩阵乘法。利用 k 的二进制表示和矩阵乘法结合律，可以使用快速幂把乘法次数降为 O(log k)。",
                    "算法维护 result 和 base。若当前指数最低位为 1，就令 result=result·base；随后 base=base·base，指数右移一位。指数变成 0 时，result 就是 A^k。",
                    "若矩阵是 d×d，普通矩阵乘法为 O(d^3)，因此矩阵快速幂总时间复杂度为 O(d^3 log k)。矩阵维度通常较小，指数 k 可以很大。",
                    "下面以 Fibonacci 数列为例。转移矩阵 [[1,1],[1,0]] 的幂可以得到相邻 Fibonacci 数。该示例使用模 1,000,000,007，乘法中间值使用 long long，并在每次累加后取模。",
                ],
                "code": """#include <iostream>
#include <vector>

const long long MOD = 1000000007LL;
using Matrix = std::vector<std::vector<long long>>;

Matrix multiply(const Matrix& a, const Matrix& b) {
    int n = static_cast<int>(a.size());
    Matrix result(n, std::vector<long long>(n, 0));
    for (int i = 0; i < n; ++i) {
        for (int k = 0; k < n; ++k) {
            for (int j = 0; j < n; ++j) {
                result[i][j] =
                    (result[i][j] + a[i][k] * b[k][j]) % MOD;
            }
        }
    }
    return result;
}

Matrix matrix_power(Matrix base, long long exponent) {
    int n = static_cast<int>(base.size());
    Matrix result(n, std::vector<long long>(n, 0));
    for (int i = 0; i < n; ++i) result[i][i] = 1;

    while (exponent > 0) {
        if (exponent & 1LL) result = multiply(result, base);
        base = multiply(base, base);
        exponent >>= 1;
    }
    return result;
}

int main() {
    long long n;
    std::cin >> n;
    if (n == 0) {
        std::cout << 0 << std::endl;
        return 0;
    }

    Matrix transition = {{1, 1}, {1, 0}};
    Matrix result = matrix_power(transition, n - 1);
    std::cout << result[0][0] << std::endl;
    return 0;
}""",
                "input": "10",
                "output": "55",
            },
            {
                "heading": "六、数值范围与取模：矩阵计算中的安全细节",
                "paragraphs": [
                    "矩阵乘法的每个元素是多个乘积之和，普通整数矩阵可能快速超过 int 范围。应根据输入范围使用 long long，必要时使用更大的整数或专门的模乘方法。",
                    "模运算下，若 MOD 约为 10^9，两个小于 MOD 的数相乘约为 10^18，通常仍在 signed long long 范围内；但若模数更大或累加很多项，就必须进一步检查乘法和加法是否溢出。",
                    "矩阵快速幂每次乘法都要对结果元素取模，不能只在最后一步取模，否则中间值可能溢出。",
                    "若题目要求精确实数运算，还要考虑浮点误差和精度；本课竞赛示例使用整数矩阵与取模运算，避免把浮点误差引入基础模板。",
                ],
            },
            {
                "heading": "七、如何判断矩阵方法是否适用",
                "paragraphs": [
                    "当递推状态可以写成固定维度的线性变换，且需要计算很大的第 k 项时，可以考虑矩阵快速幂。先把递推式改写为向量状态，再构造转移矩阵。",
                    "矩阵乘法适合表达多维线性组合；若题目只是求一个普通区间和或简单累加，直接循环或前缀和通常更简单，不必为了使用矩阵而使用矩阵。",
                    "矩阵维度 d 决定每次乘法的成本 O(d^3)。若 d 很大，即使指数只有 log k 次乘法，也可能超时；要结合维度、指数和模数分析。",
                    "使用矩阵快速幂前，先验证状态向量顺序、转移矩阵方向和初始向量。把行向量与列向量的约定混用，是最常见的建模错误之一。",
                ],
            },
            {
                "heading": "八、实现检查与知识总结",
                "paragraphs": [
                    "矩阵加法要求维度完全相同；矩阵乘法要求左矩阵列数等于右矩阵行数；结果矩阵维度是左行数乘右列数。",
                    "矩阵乘法的三重循环要保证累加下标 k 对应左矩阵列和右矩阵行。改变循环顺序可以改善缓存访问，但不能改变数学上的求和范围。",
                    "矩阵快速幂的 result 初始为单位矩阵；指数为 0 时结果必须是单位矩阵。Fibonacci 示例单独处理 n=0，避免计算负指数。",
                    "最后检查四件事：维度是否合法、状态向量方向一致、整数类型足够、取模发生在每次矩阵乘法累加过程中。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把数学向量与 C++ std::vector 容器当成同一个概念。",
                "why": "数学向量描述有序数值分量及其运算，std::vector 是保存元素的动态数组容器。",
                "fix": "先说明数学对象，再使用 std::vector 存储它的分量。",
            },
            {
                "mistake": "矩阵相加时忽略行数和列数必须相同。",
                "why": "对应元素只有在两个矩阵形状一致时才能一一相加。",
                "fix": "先检查两个矩阵的维度，再按相同下标相加。",
            },
            {
                "mistake": "矩阵乘法时只检查左矩阵行数和右矩阵列数。",
                "why": "乘法的必要条件是左矩阵列数等于右矩阵行数。",
                "fix": "若 A 为 m×n，B 必须为 n×p，结果才是 m×p。",
            },
            {
                "mistake": "矩阵乘法把对应位置直接相乘。",
                "why": "矩阵乘法的每个结果元素是左矩阵的一行与右矩阵的一列做点积。",
                "fix": "使用 i、k、j 三层循环，并沿 k 累加 A[i][k]*B[k][j]。",
            },
            {
                "mistake": "认为矩阵乘法满足交换律。",
                "why": "一般 A·B 不等于 B·A，甚至 B·A 可能维度不匹配。",
                "fix": "严格按照乘法顺序和维度规则计算，不交换矩阵顺序。",
            },
            {
                "mistake": "矩阵快速幂的结果矩阵初始化为全零矩阵。",
                "why": "快速幂的累乘单位元是单位矩阵，不是零矩阵。",
                "fix": "result 初始化为主对角线为 1、其他位置为 0 的单位矩阵。",
            },
            {
                "mistake": "矩阵快速幂只在最后一次乘法后取模。",
                "why": "中间乘积和累加可能在取模前就发生整数溢出。",
                "fix": "每次矩阵乘法的每个累加步骤都按模数约简，并使用足够宽的整数类型。",
            },
            {
                "mistake": "Fibonacci 矩阵快速幂没有处理 n=0。",
                "why": "示例使用 A^(n-1)，n=0 会产生负指数。",
                "fix": "先单独处理 F0=0，再对 n≥1 计算 A^(n-1)。",
            },
            {
                "mistake": "矩阵维度很大时仍然盲目使用 O(d^3 log k) 快速幂。",
                "why": "对数级乘法次数并不代表每次乘法成本很低。",
                "fix": "同时估算矩阵维度 d、指数 k 和 O(d^3 log k) 的总操作量。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-linear-algebra-ex1",
                "level": "基础巩固",
                "prompt": "向量 a=(1,2,3)，b=(4,5,6)。求 a+b 和 a·b。",
                "input": "",
                "output": "a+b=(5,7,9)，a·b=32。",
                "hint": "向量加法按分量相加，点积按分量相乘后求和。",
            },
            {
                "id": "intermediate-linear-algebra-ex2",
                "level": "综合应用",
                "prompt": "A 是 2×3 矩阵，B 是 3×4 矩阵。A·B 的结果矩阵是什么维度？",
                "input": "",
                "output": "2×4。左矩阵列数 3 等于右矩阵行数 3，结果保留左行数和右列数。",
                "hint": "A(m×n)·B(n×p) 的结果是 m×p。",
            },
            {
                "id": "intermediate-linear-algebra-ex3",
                "level": "迁移挑战",
                "prompt": "为什么计算 Fibonacci 数列第 n 项时可以使用 2×2 矩阵快速幂？",
                "input": "",
                "output": "因为状态 (F_n,F_{n-1}) 可以由固定转移矩阵 [[1,1],[1,0]] 乘以前一状态得到，重复 n-1 次转移可以用二进制快速幂计算。",
                "hint": "先把 F_n=F_{n-1}+F_{n-2} 改写成两个相邻状态的向量转移。",
            },
        ],
        "summary": [
            "向量是有序数值分量，矩阵按行和列组织数值；std::vector 只是常用存储容器。",
            "向量加法要求维度相同，点积结果是一个数。",
            "A(m×n)·B(n×p) 的结果为 m×p 矩阵，每个元素是行与列的点积。",
            "矩阵乘法满足结合律但通常不满足交换律；单位矩阵是乘法单位元。",
            "矩阵快速幂利用二进制分解，把 k 次重复矩阵乘法降为 O(log k) 次。",
            "d×d 普通矩阵乘法为 O(d^3)，矩阵快速幂总时间 O(d^3 log k)。",
            "使用 long long 并在每次矩阵乘法累加时取模，避免中间值溢出。",
        ],
        "mastery_check": [
            "我能区分数学向量与 C++ std::vector。",
            "我能计算向量加法、数乘和点积。",
            "我能说出矩阵的行数、列数和元素下标含义。",
            "我能判断两个矩阵能否相加或相乘，并写出结果维度。",
            "我能实现矩阵乘法的三重循环。",
            "我能解释单位矩阵、转置和矩阵乘法不满足交换律。",
            "我能用单位矩阵初始化矩阵快速幂的结果。",
            "我能说明矩阵快速幂为何只需要 O(log k) 次矩阵乘法。",
            "我能选择合适整数类型并在模乘中避免溢出。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课以向量和矩阵基本运算为主线，矩阵快速幂作为信息学竞赛中的应用拓展。教学时先让学生判断维度和手算矩阵元素，再写三重循环，最后讲快速幂。洛谷映射尚未逐题核验，保持空映射。",
    }
]
