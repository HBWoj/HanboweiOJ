"""Intermediate lesson: elementary probability, expectation, variance, and Bayes' rule."""

INTERMEDIATE_PROBABILITY_LESSONS = [
    {
        "id": "intermediate.math.probability.lesson-01",
        "knowledge_point_id": "intermediate.math.probability",
        "title": "概率论基础：概率、期望、方差与贝叶斯公式",
        "stage": "intermediate",
        "difficulty": 8,
        "duration_minutes": 180,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [25],
            "knowledge": "理解概率、期望、方差和贝叶斯公式。",
        },
        "status": "published",
        "version": 1,
        "audience": "已掌握初等计数、分数、小数、循环和 long double 的提高级学习者",
        "prerequisites": [
            "能计算有限集合中的计数结果和简单组合数。",
            "理解分数、小数、百分数及其相互转换。",
            "能使用循环完成求和，并理解浮点数近似表示。",
            "能根据题目含义识别随机试验、事件和可能结果。",
        ],
        "objectives": [
            "理解随机试验、样本空间、事件和概率的基本含义。",
            "掌握有限等可能样本空间中概率等于有利结果数除以总结果数的计算条件。",
            "理解条件概率、事件独立性及二者之间的区别。",
            "能使用全概率公式把互斥且完备的情况拆分求和。",
            "能根据先验概率和条件概率使用贝叶斯公式计算后验概率。",
            "理解离散随机变量的概率分布、期望和方差定义。",
            "掌握期望的线性性质，并知道方差相加需要相应的独立性条件。",
            "能用 C++17 计算离散分布的期望、方差和简单贝叶斯后验概率。",
            "能检查概率范围、分布归一性、零分母和浮点精度问题。",
        ],
        "core_idea": "概率描述随机事件发生的可能性；期望描述随机变量的平均取值水平；方差描述取值围绕期望的离散程度。计算时必须先确认样本空间或概率分布是否完整，再使用相应公式。条件概率不能与独立性混为一谈，贝叶斯公式也不能在分母为零时使用。",
        "classroom_exercises": [
            "掷一枚均匀六面骰子，分别计算点数为偶数、点数大于 4 的概率，并计算两个事件同时发生的概率。",
            "给出一个三点离散分布，逐项计算期望 E(X)、二阶矩 E(X²) 和方差 Var(X)。",
            "给出疾病先验概率、检测灵敏度和假阳性率，使用全概率公式计算检测阳性概率，再用贝叶斯公式计算阳性后的后验概率。",
        ],
        "previous_lesson_id": "intermediate.math.linear_algebra.lesson-01",
        "sections": [
            {
                "heading": "一、随机试验、样本空间与事件",
                "paragraphs": [
                    "随机试验是在相同条件下可以重复进行、结果事先不能确定但所有可能结果可以描述的过程。例如掷骰子、抽取一张卡片或观察一次设备检测结果。",
                    "样本空间 Ω 是一次试验所有可能基本结果组成的集合。事件 A 是样本空间的一个子集；当试验结果属于 A 时，就说事件 A 发生。必然事件是 Ω 本身，不可能事件是空集。",
                    "概率 P(A) 用来描述事件 A 发生的可能性，取值范围为 0 到 1。若有限样本空间中的每个基本结果等可能，则 P(A)=A 中基本结果数/Ω 中基本结果总数。只有满足等可能条件，才能直接使用有利结果数除以总数。",
                    "频率是重复试验中事件实际发生次数占总次数的比例。频率会随试验次数和结果变化；在适当条件下，大量重复试验的频率通常会表现出接近理论概率的趋势，但频率不等于某一次试验的确定结果。",
                    "概率计算首先要把试验条件和样本空间说清楚。比如一枚公平骰子的六个点数等可能；若骰子不公平，就不能把每个点数都简单看成 1/6。",
                ],
            },
            {
                "heading": "二、有限等可能模型与基本概率",
                "paragraphs": [
                    "在有限等可能模型中，若样本空间有 N 个基本结果，事件 A 包含 M 个基本结果，则 P(A)=M/N。计算的关键是正确计数，而不是先套公式再猜分子。",
                    "例如掷一枚公平六面骰子，样本空间为 {1,2,3,4,5,6}。偶数事件为 {2,4,6}，所以概率为 3/6=1/2；大于 4 的事件为 {5,6}，概率为 2/6=1/3。",
                    "互斥事件不能同时发生。若 A 与 B 互斥，则 P(A∪B)=P(A)+P(B)。一般情况下，两个事件可能有重叠，必须减去交集：P(A∪B)=P(A)+P(B)-P(A∩B)。",
                    "补事件 A 的概率为 P(A的补集)=1-P(A)。当直接计数不方便时，可以先计算事件不发生的情况，再用 1 减去它。",
                ],
                "code": """#include <iomanip>
#include <iostream>

int main() {
    long long total, favorable;
    std::cin >> total >> favorable;
    if (total <= 0 || favorable < 0 || favorable > total) {
        return 0;
    }
    long double probability = static_cast<long double>(favorable) /
                              static_cast<long double>(total);
    std::cout << std::fixed << std::setprecision(4)
              << probability << '\\n';
    return 0;
}""",
                "input": "6 3",
                "output": "0.5000",
            },
            {
                "heading": "三、条件概率与独立事件",
                "paragraphs": [
                    "条件概率 P(A|B) 表示在事件 B 已经发生的条件下，事件 A 发生的概率。当 P(B)>0 时，P(A|B)=P(A∩B)/P(B)。条件概率改变了观察范围：现在只在 B 发生的结果中考察 A。",
                    "独立事件表示一个事件是否发生不会改变另一个事件的概率。若 A、B 独立，则 P(A∩B)=P(A)P(B)；当 P(B)>0 时，也有 P(A|B)=P(A)。",
                    "条件概率和独立性不是同一个概念。条件概率是一个计算对象；独立性是一种关系。通常 P(A|B) 不等于 P(A)，这说明 A 与 B 不独立。",
                    "互斥且概率都大于 0 的两个事件不可能独立：若互斥，则交集概率为 0；若独立，则交集概率应等于两个正概率的乘积，大于 0，产生矛盾。",
                ],
            },
            {
                "heading": "四、离散随机变量、期望与方差",
                "paragraphs": [
                    "随机变量 X 把随机试验的结果映射为数值。离散随机变量只取有限个或可数个可能值。它的概率分布列出每个取值 x_i 及其概率 p_i，要求每个 p_i≥0 且所有概率之和为 1。",
                    "期望 E(X)=Σx_i p_i，是按概率加权的平均值。期望不一定是随机变量实际可能取到的值；例如公平骰子的期望是 3.5，但骰子不会掷出 3.5。",
                    "方差 Var(X)=E((X-E(X))²)，用于衡量取值围绕期望的离散程度。展开可得 Var(X)=E(X²)-E(X)²，其中 E(X²)=Σx_i²p_i。方差总是不小于 0，标准差是方差的平方根。",
                    "计算机程序可先遍历分布求 mean=Σx_i*p_i，再遍历一次求 variance=Σ(x_i-mean)²*p_i。两次遍历直观且数值稳定；使用浮点数时仍要考虑舍入误差。",
                ],
                "code": """#include <cmath>
#include <iomanip>
#include <iostream>
#include <vector>

int main() {
    int n;
    std::cin >> n;
    if (n <= 0) return 0;

    std::vector<long double> value(n), probability(n);
    long double sum_probability = 0;
    for (int i = 0; i < n; ++i) {
        if (!(std::cin >> value[i] >> probability[i]) ||
            !std::isfinite(value[i]) || !std::isfinite(probability[i]) ||
            probability[i] < 0 || probability[i] > 1) {
            return 0;
        }
        sum_probability += probability[i];
    }
    if (std::fabs(sum_probability - 1.0L) > 1e-12L) return 0;

    long double mean = 0;
    for (int i = 0; i < n; ++i) {
        mean += value[i] * probability[i];
    }

    long double variance = 0;
    for (int i = 0; i < n; ++i) {
        long double difference = value[i] - mean;
        variance += difference * difference * probability[i];
    }

    std::cout << std::fixed << std::setprecision(4)
              << mean << ' ' << variance << '\\n';
    return 0;
}""",
                "input": "3\n0 0.25\n1 0.50\n2 0.25",
                "output": "1.0000 0.5000",
            },
            {
                "heading": "五、期望的线性性质与常见误区",
                "paragraphs": [
                    "期望具有线性性质：E(X+Y)=E(X)+E(Y)，更一般地 E(aX+bY+c)=aE(X)+bE(Y)+c。这个性质不要求 X、Y 相互独立，是分析复杂随机变量时非常有用的工具。",
                    "若 X_1,...,X_n 分别表示 n 次试验是否成功，成功记为 1、失败记为 0，则总成功次数 S=X_1+...+X_n。若每次成功概率分别为 p_i，则 E(S)=p_1+...+p_n；即使这些试验之间有关联，期望的线性性质仍成立。",
                    "若 n 次试验相互独立且成功概率都为 p，则成功次数服从二项分布，期望为 np，方差为 np(1-p)。其中期望 np 可以由线性性质直接得到；方差公式还使用了独立性。",
                    "不能把所有期望公式都误认为需要独立性。期望可直接相加；但一般 Var(X+Y)=Var(X)+Var(Y)+2Cov(X,Y)，只有协方差为 0 时才能去掉最后一项。独立是协方差为 0 的充分条件之一。",
                ],
            },
            {
                "heading": "六、全概率公式与贝叶斯公式",
                "paragraphs": [
                    "若事件 B_1,...,B_n 两两互斥且合起来覆盖整个样本空间，它们构成一个完备划分。对任意事件 A，有 P(A)=ΣP(A|B_i)P(B_i)，这称为全概率公式。它把一个复杂事件按不同原因或类别拆分。",
                    "贝叶斯公式用于在观察到结果后反推原因。对 P(B)>0，有 P(A|B)=P(B|A)P(A)/P(B)。分子由先验概率和似然相乘得到，分母可通过全概率公式计算。",
                    "在只有 A 与其补事件两种原因的情形下，P(A|B)=P(B|A)P(A)/[P(B|A)P(A)+P(B|非A)P(非A)]。其中 P(A) 是先验概率，P(B|A) 是 A 发生时观察到 B 的概率，计算出的 P(A|B) 是后验概率。",
                    "检测类问题尤其容易混淆灵敏度与阳性预测值。灵敏度是 P(检测阳性|确有目标事件)，而阳性预测值是 P(确有目标事件|检测阳性)。二者方向相反，不能直接画等号。",
                ],
                "code": """#include <cmath>
#include <iomanip>
#include <iostream>

int main() {
    long double prior, positive_if_true, positive_if_false;
    if (!(std::cin >> prior >> positive_if_true >> positive_if_false) ||
        !std::isfinite(prior) || !std::isfinite(positive_if_true) ||
        !std::isfinite(positive_if_false)) {
        return 0;
    }
    if (prior < 0 || prior > 1 ||
        positive_if_true < 0 || positive_if_true > 1 ||
        positive_if_false < 0 || positive_if_false > 1) {
        return 0;
    }

    long double numerator = prior * positive_if_true;
    long double denominator =
        numerator + (1 - prior) * positive_if_false;
    if (denominator <= 0) return 0;

    long double posterior = numerator / denominator;
    std::cout << std::fixed << std::setprecision(4)
              << posterior << '\\n';
    return 0;
}""",
                "input": "0.4 0.9 0.2",
                "output": "0.7500",
            },
            {
                "heading": "七、概率程序的数值与边界检查",
                "paragraphs": [
                    "概率值必须位于 [0,1]。离散分布的所有概率之和应为 1；由于小数在计算机中通常采用近似表示，程序检查总和时应使用容差，而不是直接用 == 比较浮点数。",
                    "贝叶斯公式的分母是观察到证据 B 的概率。若分母为 0，说明在当前模型下 B 不可能发生，后验概率没有定义，程序不能继续除法。",
                    "浮点数输出应按题目要求控制精度。setprecision 与 fixed 配合时，setprecision(4) 表示小数点后四位；若没有 fixed，含义会变成有效数字位数。",
                    "当随机变量取值很大或概率分布项很多时，累加结果可能需要 long double。即便使用更高精度类型，也要根据输入范围估算中间乘积和平方是否会超出类型范围。",
                ],
            },
            {
                "heading": "八、总结：先建模，再选公式",
                "paragraphs": [
                    "有限等可能模型中，概率等于有利基本结果数除以全部基本结果数；使用该公式前必须确认每个基本结果等可能。",
                    "条件概率是在已知某事件发生后重新计算概率；独立性表示一个事件不会改变另一个事件的概率。互斥不等于独立。",
                    "离散随机变量的期望是概率加权平均，方差衡量围绕期望的离散程度。期望具有线性性质，不要求随机变量独立。",
                    "全概率公式按互斥完备的原因分类求和；贝叶斯公式根据观察结果更新先验概率，必须确认分母大于 0。",
                    "程序实现要检查概率范围、分布总和、零分母和浮点精度，并区分 P(A|B) 与 P(B|A) 的含义。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "不检查等可能条件就使用有利结果数除以总结果数。",
                "why": "这个计数公式要求样本空间中的基本结果等可能。",
                "fix": "先说明样本空间和每个基本结果的概率；不等可能时按各结果概率求和。",
            },
            {
                "mistake": "把频率当成单次试验的确定概率。",
                "why": "频率是有限次试验的观测比例，会随样本变化。",
                "fix": "区分理论模型中的概率和实际重复试验得到的频率。",
            },
            {
                "mistake": "把互斥事件误认为独立事件。",
                "why": "两个正概率的互斥事件不可能独立。",
                "fix": "分别检查交集概率是否为 0，以及是否满足 P(A∩B)=P(A)P(B)。",
            },
            {
                "mistake": "把条件概率 P(A|B) 写成 P(A∩B)/P(A)。",
                "why": "已知 B 发生后，新的样本范围是 B，因此分母应为 P(B)。",
                "fix": "牢记 P(A|B)=P(A∩B)/P(B)，并检查 P(B)>0。",
            },
            {
                "mistake": "把贝叶斯公式中的灵敏度当成阳性预测值。",
                "why": "P(阳性|有目标事件) 与 P(有目标事件|阳性) 方向相反。",
                "fix": "先明确已知条件和要求的事件，再写条件概率符号。",
            },
            {
                "mistake": "把期望误认为随机变量一定会取到的值。",
                "why": "期望是概率加权平均，可以落在两个可能取值之间。",
                "fix": "把期望理解为长期平均水平，而不是一次试验的结果。",
            },
            {
                "mistake": "认为期望线性相加必须要求独立。",
                "why": "期望的线性性质对任意具有有限期望的随机变量成立。",
                "fix": "区分期望的线性性质与方差相加所需的独立性或零协方差条件。",
            },
            {
                "mistake": "把 Var(X+Y) 总是写成 Var(X)+Var(Y)。",
                "why": "一般还包含 2Cov(X,Y) 项。",
                "fix": "先检查协方差；只有在协方差为 0 时才能直接相加。",
            },
            {
                "mistake": "使用贝叶斯公式时没有检查分母。",
                "why": "证据事件概率为 0 时，条件概率没有定义。",
                "fix": "先计算全概率分母，并在分母大于 0 时再做除法。",
            },
            {
                "mistake": "用浮点数直接判断概率总和是否严格等于 1。",
                "why": "浮点数通常无法精确表示许多十进制小数。",
                "fix": "使用 long double，并采用合适的绝对误差容差进行比较。",
            },
        ],
        "exercises": [
            {
                "id": "intermediate-probability-ex1",
                "level": "基础巩固",
                "prompt": "掷一枚公平六面骰子，事件 A 为点数是偶数，事件 B 为点数大于 4。求 P(A)、P(B) 和 P(A∩B)。",
                "input": "",
                "output": "P(A)=3/6=1/2，P(B)=2/6=1/3，A∩B={6}，所以 P(A∩B)=1/6。",
                "hint": "先列出样本空间中的六个等可能结果，再写出两个事件包含的结果。",
            },
            {
                "id": "intermediate-probability-ex2",
                "level": "综合应用",
                "prompt": "随机变量 X 以相同概率取 0 和 2。求 E(X) 与 Var(X)。",
                "input": "",
                "output": "E(X)=1；Var(X)=0.5*(0-1)^2+0.5*(2-1)^2=1。",
                "hint": "先求期望，再按 Var(X)=Σ(x-E(X))²P(X=x) 计算。",
            },
            {
                "id": "intermediate-probability-ex3",
                "level": "迁移挑战",
                "prompt": "某事件先验概率为 0.01，检测灵敏度为 0.99，假阳性率为 0.05。已知检测阳性，求事件真实发生的后验概率（保留四位小数）。",
                "input": "",
                "output": "0.01*0.99 / (0.01*0.99 + 0.99*0.05) ≈ 0.1667。",
                "hint": "分母是检测阳性的全概率，不要把灵敏度直接当作后验概率。",
            },
        ],
        "summary": [
            "概率计算要先定义随机试验、样本空间和事件；有利结果数除以总数要求基本结果等可能。",
            "条件概率 P(A|B)=P(A∩B)/P(B)，独立事件满足 P(A∩B)=P(A)P(B)。",
            "离散随机变量期望 E(X)=Σxp，方差 Var(X)=Σ(x-E(X))²p。",
            "期望具有线性性质，不要求独立；方差相加一般还要考虑协方差。",
            "全概率公式按互斥完备的情况划分求和；贝叶斯公式用观察结果更新先验概率。",
            "贝叶斯计算要区分灵敏度与后验概率，并检查证据概率分母是否为正。",
            "程序中检查概率范围、分布归一性、浮点容差和输出精度。",
        ],
        "mastery_check": [
            "我能说明随机试验、样本空间和事件的含义。",
            "我知道何时可以使用有利结果数除以总结果数。",
            "我能区分互斥事件、独立事件和条件概率。",
            "我能正确写出 P(A|B) 的定义并检查分母。",
            "我能根据离散分布计算期望、二阶矩和方差。",
            "我能说明期望的线性性质不要求随机变量独立。",
            "我知道方差相加时为什么要考虑协方差或独立性。",
            "我能根据完备事件划分使用全概率公式。",
            "我能区分贝叶斯公式中的先验概率、似然和后验概率。",
            "我能用 C++17 计算简单离散分布的期望方差和贝叶斯后验概率。",
            "我能处理概率越界、分布总和误差和零分母等边界情况。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课重点是概率建模、条件概率、独立性、离散期望方差、全概率与贝叶斯更新。教学时应反复强调条件概率的方向，并区分期望线性性质与方差相加条件。贝叶斯例题只用于数学建模，不将概率结果解释为对个体的确定判断。洛谷映射尚未逐题核验，保持空映射。",
    }
]
