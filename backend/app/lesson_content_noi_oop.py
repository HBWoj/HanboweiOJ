"""NOI-level C++ object-oriented design lesson."""

NOI_OBJECT_ORIENTED_PROGRAMMING_LESSONS = [
    {
        "id": "noi.cpp.oop.lesson-01",
        "knowledge_point_id": "noi.cpp.oop",
        "title": "面向对象程序设计：封装、组合、继承与多态",
        "stage": "noi",
        "difficulty": 8,
        "duration_minutes": 180,
        "source": {
            "syllabus": "CCF-NOI-2025",
            "printed_pages": [26],
            "knowledge": "深入理解面向对象程序设计思想。",
        },
        "status": "published",
        "version": 1,
        "audience": "已熟悉 C++ 函数、结构体、引用、指针和 STL 容器的 NOI 级学习者",
        "prerequisites": [
            "掌握结构体、函数、引用和 const 的基本用法。",
            "理解指针、对象生命周期和动态内存管理。",
            "能够使用 vector、string 和 C++17 基础语法。",
        ],
        "objectives": [
            "理解类、对象、状态、行为及职责划分。",
            "掌握 public、private、protected 和封装不变量。",
            "掌握构造函数、成员初始化列表、析构函数和 const 成员函数。",
            "理解 RAII 与标准库智能指针的资源管理思想。",
            "区分组合表达的 has-a 关系和继承表达的 is-a 关系。",
            "掌握虚函数、override、抽象类和动态绑定。",
            "理解多态基类虚析构函数及对象切片问题。",
            "能根据语义设计小型、可测试的 C++17 类结构。",
        ],
        "core_idea": "面向对象不是把所有代码都写进 class，而是围绕职责组织状态与行为：封装保护对象不变量，组合表达对象由其他对象构成，继承表达可替代的类型关系，多态让同一接口在运行时呈现不同实现。设计时优先保证语义清晰、生命周期安全和接口稳定。",
        "classroom_exercises": [
            "设计 BankAccount 类，余额私有，通过 deposit 和 withdraw 修改，并阻止非法金额和透支。",
            "设计 Team 与 Player，判断球队拥有球员应使用组合还是继承。",
            "设计 Shape、Circle 和 Rectangle，统一计算面积并解释虚析构函数的作用。",
        ],
        "previous_lesson_id": None,
        "sections": [
            {
                "heading": "一、类、对象与职责",
                "paragraphs": [
                    "过程式程序常把数据和处理数据的函数分开组织。规模变大后，多个位置直接修改同一份数据，容易使约束分散、状态不一致，也难以判断谁负责维护数据。",
                    "类描述一类对象的状态和行为，对象是类的具体实例。数据成员描述状态，成员函数描述对象能够执行的操作。类设计应围绕清晰职责，而不是把系统所有功能堆进一个巨型类。",
                    "面向对象不是语法装饰。简单算法题通常用数组、函数和结构体更直接；当问题确实包含稳定实体、状态约束和协作关系时，类才有组织价值。",
                ],
            },
            {
                "heading": "二、封装、访问控制与对象不变量",
                "paragraphs": [
                    "public 成员可由类外代码访问；private 成员只能由类成员和友元访问；protected 还允许派生类访问。访问控制是接口设计机制，不是安全边界。",
                    "对象不变量是对象处于有效状态时必须满足的条件，例如账户余额不能为负。封装通过隐藏状态、提供受控操作，让对象在修改数据时统一检查规则。",
                    "不要为了方便把所有成员设为 public。公开字段允许调用者绕过校验，后续修改内部表示也会影响外部代码。只读查询函数通常声明为 const，表达不会修改对象可观察状态的承诺。",
                ],
                "code": "#include <iostream>\n#include <string>\nclass Account {\nprivate:\n    std::string owner_;\n    long long balance_;\npublic:\n    Account(std::string owner, long long balance)\n        : owner_(std::move(owner)), balance_(balance >= 0 ? balance : 0) {}\n    bool deposit(long long amount) {\n        if (amount <= 0) return false;\n        balance_ += amount;\n        return true;\n    }\n    bool withdraw(long long amount) {\n        if (amount <= 0 || amount > balance_) return false;\n        balance_ -= amount;\n        return true;\n    }\n    long long balance() const { return balance_; }\n    const std::string& owner() const { return owner_; }\n};\nint main() {\n    Account account(\"Lin\", 100);\n    account.deposit(50);\n    account.withdraw(30);\n    std::cout << account.owner() << ' ' << account.balance() << '\\n';\n}",
                "input": "",
                "output": "Lin 120",
            },
            {
                "heading": "三、构造、析构与 RAII",
                "paragraphs": [
                    "构造函数在对象创建时建立初始状态。成员初始化列表在进入构造函数体之前初始化成员；成员实际初始化顺序由它们在类中的声明顺序决定，而不是初始化列表的书写顺序。",
                    "析构函数在对象生命周期结束时执行清理。RAII 将资源获取与对象初始化绑定、资源释放与对象析构绑定。string、vector、unique_ptr 等标准库类型已经实现资源管理，通常不需要手写 new/delete。",
                    "构造函数应让对象从一开始就处于有效状态。对复杂资源优先使用标准库类型和智能指针，明确所有权，减少泄漏、重复释放和悬空引用。",
                ],
            },
            {
                "heading": "四、组合优先与 has-a 关系",
                "paragraphs": [
                    "组合表示一个对象包含另一个对象作为成员，描述 has-a 关系。例如 Team 拥有多个 Player，Car 拥有 Engine。外层对象负责组织内部对象的协作。",
                    "组合有助于职责分离：Team 管理队伍成员，Player 管理单个球员信息。两者不必共享父类，也不需要把所有行为放入同一个类。",
                    "组合通常比继承灵活。只要公开接口稳定，内部实现可以替换，而调用者无需了解内部由一个对象还是多个对象完成工作。",
                ],
                "code": "#include <iostream>\n#include <string>\n#include <utility>\n#include <vector>\nclass Team {\nprivate:\n    std::string name_;\n    std::vector<std::string> players_;\npublic:\n    explicit Team(std::string name) : name_(std::move(name)) {}\n    void add_player(const std::string& player) { players_.push_back(player); }\n    void print() const {\n        std::cout << name_ << ':';\n        for (const auto& player : players_) std::cout << ' ' << player;\n        std::cout << '\\n';\n    }\n};\nint main() {\n    Team team(\"Falcons\");\n    team.add_player(\"A\");\n    team.add_player(\"B\");\n    team.print();\n}",
                "input": "",
                "output": "Falcons: A B",
            },
            {
                "heading": "五、继承、重写与可替代性",
                "paragraphs": [
                    "继承可以表达 is-a 关系：派生类确实是一种基类，并且能够遵守基类接口约定时，public 继承才有合理语义。例如 Circle 是一种 Shape。",
                    "派生类可以增加成员，也可以重写基类虚函数。建议显式写 override，让编译器检查签名是否真正匹配。参数、const 限定不匹配时，可能只是定义了另一个函数。",
                    "继承关系必须满足行为约定，而不仅是代码复用。若派生类无法遵守基类承诺，不应为了少写代码而继承；优先考虑组合。派生对象按值赋给基类对象会发生对象切片，多态访问应使用基类引用或指针。",
                ],
            },
            {
                "heading": "六、虚函数、多态与抽象类",
                "paragraphs": [
                    "基类成员函数声明为 virtual 后，通过基类指针或引用调用时，运行时会根据对象实际动态类型选择最终重写版本，这称为动态绑定。",
                    "抽象类至少包含一个纯虚函数，形式为 virtual 返回类型 函数名(...) = 0。抽象类不能直接创建对象，常用于定义派生类必须实现的接口。",
                    "若通过基类指针删除派生对象，基类析构函数应为 virtual，保证完整析构链。多态对象可用 vector<unique_ptr<Base>> 管理，智能指针明确所有权并在容器销毁时自动释放。",
                    "多态适合相同操作、不同实现的场景。例如 Shape 的 area 对 Circle 和 Rectangle 有不同计算方式，调用者只依赖 Shape 接口。",
                ],
                "code": "#include <iomanip>\n#include <iostream>\n#include <memory>\n#include <vector>\nclass Shape {\npublic:\n    virtual ~Shape() = default;\n    virtual double area() const = 0;\n};\nclass Circle : public Shape {\n    double radius_;\npublic:\n    explicit Circle(double radius) : radius_(radius) {}\n    double area() const override { return 3.141592653589793 * radius_ * radius_; }\n};\nclass Rectangle : public Shape {\n    double width_, height_;\npublic:\n    Rectangle(double width, double height) : width_(width), height_(height) {}\n    double area() const override { return width_ * height_; }\n};\nint main() {\n    std::vector<std::unique_ptr<Shape>> shapes;\n    shapes.push_back(std::make_unique<Circle>(2.0));\n    shapes.push_back(std::make_unique<Rectangle>(3.0, 4.0));\n    double total = 0;\n    for (const auto& shape : shapes) total += shape->area();\n    std::cout << std::fixed << std::setprecision(2) << total << '\\n';\n}",
                "input": "",
                "output": "24.57",
            },
            {
                "heading": "七、对象生命周期与常见设计边界",
                "paragraphs": [
                    "优先使用值语义和标准库容器管理普通数据；需要动态多态所有权时优先 unique_ptr；只有确实需要共享所有权时才考虑 shared_ptr。裸指针通常表示不拥有对象的观察关系。",
                    "避免在基类构造函数中调用可被派生类重写的虚函数来期待派生类行为。构造期间派生部分尚未完成初始化，虚调用不会按完整派生对象方式分派。",
                    "不要建立过深继承层级，也不要仅凭代码相似就继承。竞赛程序应选择容易证明正确、易于调试的表示方式，不必为简单题强行引入复杂类体系。",
                ],
            },
            {
                "heading": "八、总结：从语义出发设计类",
                "paragraphs": [
                    "先回答对象负责什么、拥有什么、对外承诺什么，再决定数据成员和成员函数。封装保护不变量，构造和析构管理生命周期。",
                    "组合表达 has-a；继承表达可替代的 is-a；多态通过基类接口实现运行时分派。override、虚析构函数和智能指针共同帮助代码更可靠。",
                    "设计优先级是语义正确、接口清楚、所有权明确、实现可测试。面向对象不是目的，解决问题才是目的。",
                ],
            },
        ],
        "common_mistakes": [
            {
                "mistake": "把所有数据成员设为 public。",
                "why": "调用者可以绕过校验破坏对象不变量。",
                "fix": "隐藏状态，通过公开行为修改对象。",
            },
            {
                "mistake": "认为 class 和 struct 完全不同。",
                "why": "二者均可定义成员函数、构造函数和继承，主要默认访问权限不同。",
                "fix": "记住 class 默认 private，struct 默认 public。",
            },
            {
                "mistake": "认为初始化列表书写顺序决定初始化顺序。",
                "why": "实际顺序由成员声明顺序决定。",
                "fix": "按成员声明顺序书写初始化列表。",
            },
            {
                "mistake": "查询函数遗漏 const。",
                "why": "const 对象不能调用非 const 成员函数。",
                "fix": "不修改对象状态的成员函数尽量声明为 const。",
            },
            {
                "mistake": "把组合和继承都当成代码复用工具。",
                "why": "组合表达 has-a，继承表达可替代的 is-a。",
                "fix": "先判断语义关系，不能替代时优先组合。",
            },
            {
                "mistake": "派生类函数签名写错却以为已经重写。",
                "why": "签名差异可能定义了另一个函数。",
                "fix": "使用 override 让编译器检查。",
            },
            {
                "mistake": "通过基类对象按值保存派生对象。",
                "why": "派生部分会被切掉，发生对象切片。",
                "fix": "多态对象通过基类引用或指针访问。",
            },
            {
                "mistake": "多态基类析构函数不是 virtual。",
                "why": "经基类指针销毁派生对象不能保证完整析构链。",
                "fix": "多态基类通常声明 virtual 析构函数。",
            },
            {
                "mistake": "裸指针所有权不明确。",
                "why": "容易产生泄漏、重复释放或悬空指针。",
                "fix": "拥有对象时优先使用 unique_ptr。",
            },
            {
                "mistake": "在基类构造函数中期待虚函数调用派发到派生类。",
                "why": "派生部分尚未完成初始化。",
                "fix": "构造完成后再调用依赖派生行为的接口。",
            },
            {
                "mistake": "为复用少量代码建立很深的继承层次。",
                "why": "增加耦合并使行为难以推理。",
                "fix": "优先组合、普通函数和小型接口。",
            },
        ],
        "exercises": [
            {
                "id": "noi-oop-ex1",
                "level": "基础巩固",
                "prompt": "设计 Temperature 类，内部保存摄氏温度，禁止通过公开字段直接修改；提供设置和读取接口。说明哪些成员应为 private，读取函数为什么适合声明为 const。",
                "input": "",
                "output": "温度状态应为 private；设置函数负责校验；读取函数声明为 const。",
                "hint": "先写出对象必须保持的不变量，再决定公开接口。",
            },
            {
                "id": "noi-oop-ex2",
                "level": "综合应用",
                "prompt": "Library 包含多个 Book。Library 管理书目，Book 管理书名和编号。应使用组合还是继承？",
                "input": "",
                "output": "使用组合：Library has-a Book；图书馆不是一种图书。",
                "hint": "检查 is-a 是否成立，不要仅凭代码复用决定继承。",
            },
            {
                "id": "noi-oop-ex3",
                "level": "迁移挑战",
                "prompt": "设计 Shape 抽象基类和 Circle、Rectangle 派生类，统一调用 area()。解释 area() 为什么声明 virtual，基类析构函数为什么也应 virtual。",
                "input": "",
                "output": "area() 用虚函数实现运行时动态绑定；虚析构函数保证通过基类指针销毁派生对象时执行完整析构链。",
                "hint": "考虑调用者只持有 Shape*，实际对象可能是 Circle 或 Rectangle。",
            },
        ],
        "summary": [
            "类描述对象的状态和行为；对象是类的具体实例。",
            "封装通过访问控制和公开行为维护对象不变量。",
            "构造函数建立有效状态；初始化顺序由成员声明顺序决定；析构和 RAII 管理生命周期。",
            "不修改对象状态的查询成员函数通常声明为 const。",
            "组合表达 has-a，继承表达可替代的 is-a；语义不成立时优先组合。",
            "override 检查重写；多态通过基类指针或引用触发动态绑定。",
            "多态基类应提供虚析构函数；动态所有权优先使用智能指针。",
            "避免对象切片、所有权不清晰、过深继承和构造期间依赖派生虚调用。",
        ],
        "mastery_check": [
            "我能区分类、对象、状态和行为。",
            "我能说明 private 与 public 的职责边界。",
            "我能用对象不变量解释封装价值。",
            "我能正确使用构造函数和成员初始化列表。",
            "我知道成员初始化顺序由声明顺序决定。",
            "我能说明析构函数与 RAII 的关系。",
            "我能识别适合声明为 const 的查询函数。",
            "我能区分组合关系与继承关系。",
            "我能使用 override 并解释它的作用。",
            "我能解释虚函数和动态绑定。",
            "我能解释抽象类与纯虚函数。",
            "我能说明多态基类虚析构函数的必要性。",
            "我能识别对象切片和所有权不清晰的问题。",
            "我能根据问题语义判断是否需要面向对象设计。",
        ],
        "luogu_problems": [],
        "teacher_note": "本课定位为 NOI 级 C++ 面向对象设计思想。教学重点不是语法堆砌，而是职责、封装、不变量、生命周期、组合与可替代继承、多态及资源所有权。要求学生先解释关系语义，再写类结构。洛谷映射尚未逐题核验，保持空映射。",
    }
]
