# 开发交接记录

## 当前权威状态（2026-12-18，优先于下方历史检查点）

- 默认分支为 `main`。PR #27 已将教学型 MVP 核心集成至 main；PR #30 将校内比赛与模拟赛纳入首版范围；PR #31 已合并比赛计分算法版本化；PR #32 已合并 ASGI Runner 请求认证适配器（非生产网关）；PR #33 已合并三阶段 NOI 知识点目录覆盖测试。
- 最近代码集成提交：PR #32 merge commit `2010c796a554b99c6853fd674103b539ca077e17`。当前文档 HEAD `27c46870c36a8f9b71d6dce9572b3fa9adf6f76b` 的 main CI run `50239212696` 三个 Job 全部 success：后端 `484 passed, 1 warning`，Ruff、PostgreSQL Alembic 迁移至 `0014_contest_scoring_version`、前端依赖审计/格式/类型/生产构建、容器 non-root 和 Compose 健康检查通过。PR #33 固定知识点目录为 73/20/18，并验证阶段前缀、页码和难度范围。
- 当前可验证的教学流程包括账号/角色、NOI 课程目录与课程进度、题目版本与测试包审核/发布门禁、班级作业、比赛管理与基础计分、学习档案和教师班级学习分析。教学试点 E2E 明确验证到“提交进入持久化队列”，不执行学生代码。
- 比赛每场保存服务端分配的 `scoring_version`。新增计分语义时必须按版本分派并保留历史实现；未知版本排行榜 fail closed（HTTP 409）。
- **不可越过的安全门槛**：`ALLOW_PROBLEM_PUBLICATION=false` 保持关闭；学生 C++17 代码只可进入持久化队列，不得在 API/普通 Worker/宿主机执行。当前没有已部署的生产 Runner HTTP 服务、独立沙箱监督器、隔离执行主机与资源限制对抗验收。普通 Docker 容器不等于安全沙箱。
- Windows 本机启动、管理员/教师/学生账号流程和真实课堂试用尚未由用户设备验证。GitHub CI 通过不等于本机验收通过。按 `docs/TEACHING_PILOT_RUNBOOK.md` 进行 localhost 单机试用，不得直接暴露局域网/公网。
- 用户已授权助手根据最新 HEAD 的完整 CI、差异审查和安全门禁自主决定常规 PR 合并；不因授权而跳过验证或安全门槛。
- 未完成重点：生产 Runner 与独立沙箱、真实 C++17 E2E 与安全对抗测试；教师阶段报告/长期趋势/证据可追溯复习建议；本机实际试用验收；提高级/NOI 级课程内容整合（issue #35）和洛谷练习题逐项核验（issue #34）。


> 用途：新开发会话首先阅读本文，即可恢复 HanboweiOJ 当前状态；不要重新扫描整个仓库或重复确认已记录事项。每次结束一轮工作时更新本文件。

## 项目使命与不可变约束

- 产品：HanboweiOJ（汉波威 Online Judge），面向青少年信息学学习与教学，服务学生自学和教师教学。
- 首期语言：C++17；课程体系以 2025 年修订版 NOI 大纲为依据，覆盖入门级、提高级、NOI 级。
- 教学闭环：知识体系、题库练习、在线评测、学习档案、错题复盘、教师指导和竞赛。
- 质量底线：代码、题号、题目映射、边界条件、权限、数据一致性和安全必须经过验证；不能把未实现功能描述成已完成。
- 安全底线：当前仓库没有生产 Runner 服务端和可验收的学生代码隔离执行环境。API/Worker 不得本机执行学生代码；提交仅持久化并入队。不得将 HMAC 客户端签名误认为服务端防重放。
- 题目发布默认关闭：`ALLOW_PROBLEM_PUBLICATION=false`。
- 用户已明确授权助手自主决定 PR #24 是否合并；此前历史记录中的“不得合并”要求已被该最新授权取代。仍须通过最新 HEAD 的完整 CI、差异审查和安全门禁后，才可自行决定是否合并。

## GitHub 工作位置

- 仓库：`HBWoj/HanboweiOJ`
- 默认分支：`main`。最近一次功能代码集成是 PR #32（merge commit `2010c796a554b99c6853fd674103b539ca077e17`），加入仅供未来网关复用的 ASGI/HMAC 请求认证适配器；它不是生产 Runner 路由。
- PR #27、#30、#31、#32、#33 均已合并至 main。PR #31 的比赛计分版本化迁移为 `0014_contest_scoring_version`；PR #33 为三阶段知识点目录增加覆盖测试，当前 2025 NOI 目录基线为入门级 73、提高级 20、NOI 级 18。
- PR #32 push / pull_request CI run `50238790373`、`50238795975` 均成功，后端 483 passed、1 warning；PR #33 push/pull_request CI run `50240714473` 成功，合并后 main CI run `50241045454` 成功，后端 484 passed、1 warning，Ruff、Alembic 至 0014、前端构建和容器健康检查通过。
- 最新项目状态、路线图与交接文档应以远端 `main` 为准；每次更新后必须核对 GitHub Actions 对应最新 HEAD 的 CI，不得引用旧 SHA 的成功结果冒充最新验证。
- 用户授权助手自主决定常规 PR 合并；只有在最新 HEAD 完整 CI 通过、差异审查无阻塞问题且不越过执行安全门禁时才合并。
- 学生代码执行安全门槛：无生产 Runner 服务端、独立沙箱监督器/执行主机和对抗测试前，学生 C++17 只能持久化排队；`ALLOW_PROBLEM_PUBLICATION=false` 保持关闭。
- 本机 Windows/课堂验收仍未完成。GitHub CI 不能代替用户电脑上的 Docker 启动、账号流程和数据持久化实测。
- 课程后续工作：issue #35 跟踪提高级/NOI 级课程正文整合与原编号保留；issue #34 跟踪洛谷练习题逐项核验和课程映射。

## 最近完成的代码变更

### 学习档案分析窗口修正

文件：
- `backend/app/learning_routes.py`
- `backend/tests/test_learning_routes.py`

修正内容：
1. 500 条分析上限现在只应用于已完成、学生可见的终态评测记录（accepted、wrong_answer、TLE、MLE、runtime_error、compile_error）。
2. 排队中、编译中、评测中等待处理记录，以及 system_error，不会占用分析窗口，不会挤掉有复盘价值的已完成记录。
3. `analysis_limit_reached` 根据全部有效终态记录数判断，而不是所有提交总数。
4. 总提交数、待评测数、系统错误数仍基于完整历史分组统计。
5. 增加回归测试：大量新 queued/system_error 记录不能挤掉旧的终态记录；终态记录超过 500 条时仅分析最新 500 条。
6. 修复 Ruff formatting 后，最新基线 CI 全部通过。

相关提交（按先后）：
- `35f45472e046948cb9dba307329b2debbf10c74a` — 修正学习分析窗口过滤。
- `492cc538ce874a8285bc83c92adbb4dc2c0c97be` — 更新窗口回归测试。
- `fffad5ce0bc6d8530f6bbe3ecdec76946fad6b20` — 增加 500 条终态上限测试。
- `e5c8fc81087afef05c2bc9b9ec20ddb5d1653941` — Ruff 格式修复（后被后续提交替代）。
- `76336c91aabe006cd6c3d328e302365b66a9bdc5` — 测试文件 Ruff 格式修复，当前记录建立时的基线。

### Runner 客户端与安全文档（此前已完成）

- `backend/app/runner_client.py`：HMAC 签名 HTTPS Runner client，严格校验 HTTPS origin、请求/响应大小、Content-Length、JSON 结构、重复 JSON 键、NaN/Infinity、布尔型数值字段。
- `backend/tests/test_runner_client.py`：验证每次请求 nonce 不重复，32 位小写十六进制格式，timestamp 为十进制 ASCII。
- `docs/ISOLATED_JUDGE_RUNNER_DESIGN.md`：规定服务端必须做 canonical request HMAC 验签、时间窗口、共享原子 nonce replay store、Redis 不可用时 fail closed、密钥轮换、独立租约授权与安全日志。
- 已有可复用的服务端验签与 Redis nonce replay-store 原语（`backend/app/runner_gateway_auth.py`），但尚未集成到生产 Runner HTTP gateway，也未部署为独立服务；客户端 nonce 测试或原语存在均不代表生产防重放已验收。

## 当前模块状态摘要

- 账号/会话/角色权限：基础功能已实现。
- NOI 知识目录与课程骨架：已实现；课程内容本身仍需持续对照 2025 大纲复核。
- 题库/题目版本/测试包上传与审核：核心流程已实现；题目发布默认关闭。
- 班级/成员/作业与教师作业报告：核心流程已实现。
- 提交与评测队列：事务入队、数据库租约、heartbeat、有限重试、过期恢复、结果校验与 fencing 已实现。
- Runner：只有 HTTPS HMAC client 和设计门禁；没有生产 Runner 服务端、隔离监督器或真实 C++17 执行环境。
- 比赛：OI/ACM/custom scoring、报名/邀请、时间窗、封榜和排行榜主体已实现；真实 Runner E2E、并发规模、异常恢复和时区边界仍待验收。
- 学习档案：学生个人 API/UI 已实现；分析窗口已修正。错题归档、原因分类、复习任务、阶段报告、教师班级分析仍未完成。
- AI 教学支持：尚未开始。
- 部署、监控、备份恢复、压力测试与生产安全验收：尚未完成。

## 下一步优先级

1. 先确认本文件所在提交对应的最新 CI；若失败，先读取 job logs，修复后再继续，不要连续盲目 push。
2. 审查并推进 Runner 服务端的独立认证、防重放和 durable replay store 设计/实现；先明确隔离主机/虚拟机边界、默认禁网、资源限制、文件系统与进程限制。绝不在 API/Worker 容器内直接执行学生代码。
3. 真实 Runner 尚未安全验收前，继续完善不依赖代码执行的教学闭环。
4. 学习闭环下一步：设计错题归档和复习任务。先检查现有模型、路由、权限、作业/提交关联，再决定是否需要 migration；数据必须可追溯、幂等、可撤销/纠错，不复制或泄露 source_code；少量记录不得形成能力定论。
5. 教师班级分析必须限定 teacher ownership 与 active classroom membership，不可跨班读取。
6. 继续补齐比赛端到端、迁移升级/回滚、时区、并发和恢复测试。
7. 学习档案前端提示已明确 500 条上限针对“已完成评测记录”，保持前后端口径一致。
8. 最后更新本文件的基线 SHA、最新 CI run 与剩余任务。

## 开发工作方式

- 用户要求尽量通过 GitHub connector 直接推进，减少其本地操作；不需要频繁汇报过程。
- 开始新会话时，先读本文件，再检查 PR #24 head SHA 和该 SHA 对应的最新 CI；不必从头扫描仓库。
- 每次更新文件前先 fetch 当前文件 SHA；多次更新同一文件必须重新获取 SHA。
- 不要在 CI 尚未结束时频繁 push，以免触发 concurrency cancel-in-progress 并取消正在验证的工作。
- 不得声称能在会话结束后后台持续开发；只能在当前可用工具/会话中实际推进。


## 2026-12-16 后续验证检查点

- 当前集成分支 HEAD：`89aaa73faef733f580a0fede4ee2de9ec3e3803d`。
- 对应 GitHub Actions run：`49779129640`，最终状态 `completed / success`；frontend、backend、container-images 三个 Job 均为 success。
- 已复核 PR #24：仍为 `open`，`merged=false`，head SHA 与上述分支 HEAD 一致。**继续禁止自动合并。**
- 该检查点确认此前交接记录中的旧 HEAD/CI 提示已过期；今后以本节及 GitHub 对应 SHA 的实时状态为准。
- 下一轮应继续优先完善不依赖执行学生代码的学习闭环；真实 Runner 服务端、服务端防重放和独立隔离执行环境仍未实现，不得开放真实评测或发布题目。

## 2026-12-17 开发检查点

- 当前集成分支 HEAD：`27dd2fba3b87ac8f8ac71608aa7fd91128e36a2d`。
- 对应 GitHub Actions run：`49947429360`，最终状态 `completed / success`；frontend、backend、container-images 三个 Job 全部成功。
- 本轮修复学生作业开放时间可见性：学生列表仅返回已到开放时间的已发布作业；教师仍可提前查看自己班级的预定作业。比较使用应用生成的 timezone-aware 当前时间，避免 SQLite/PostgreSQL 时间表达式差异。
- 回归测试覆盖学生/教师对未来作业的不同可见性；修复后的最新 SHA 已通过完整 CI。
- PR #24 仍为 open、draft、merged=false；明确保持不合并。
- 学习档案现有实现与边界已复核：仅分析本人已完成且学生可见的终态结果，统计窗口 500 条；排队与系统异常分开；不读取 source_code。错题归档/复习任务仍未实现，需先做可追溯、幂等、可纠错的数据模型设计。
- 真实 Runner 服务端、服务端防重放、独立隔离执行环境仍未实现；不得开放真实 C++17 执行。

## 2026-12-17 后续检查点

- 集成分支 HEAD：`a7a8fd29a22696c45c979e2487ab003bf7a04e38`。
- 对应 CI run `49948303626`：`completed / success`；frontend、backend、container-images 三个 Job 全部成功，包含后端完整测试与迁移验证、前端 lint/typecheck/build、容器镜像非 root 检查及 Compose stack health checks。
- 学习档案前端统计卡片文案调整为“已完成评测（分析窗口内）”，避免把分析窗口内的全部终态评测记录误称为每一条都已关联知识点。
- PR #24 描述已同步修正：未来开放作业仅教师可提前预览；学生列表在开放时间到达后才返回该作业。PR #24 仍为 open/draft、merged=false，禁止擅自合并。
- 当前仍不具备生产 Runner 服务端、服务端 nonce 防重放存储和独立隔离执行监督器；不得宣称真实 C++17 评测已可用。

## 2026-12-17 作业列表体验检查点

- 当前代码 HEAD：`8a0c461cffcb661056b5a128b658ba84425981b4`；CI run `49949113201` 已完成，frontend、backend、container-images 全部 success。
- 学生作业列表在空状态中明确说明：未来作业会在开放时间到达后显示；新增“刷新作业”按钮，避免学生在开放时间到达后必须猜测为何作业仍未出现或重新寻找入口。
- 作业可见性边界仍由后端执行；前端刷新仅重新加载列表，不替代服务端授权和开放时间校验。
- PR #24 仍保持 open/draft、merged=false，不得擅自合并。


## 2026-12-17 提交公开诊断信息检查点

- 最新集成分支 HEAD：`0acbc15f7641ebdd42129c7d8c648f7c1e9e0022`。
- 对应 CI run：`49953284051`，frontend、backend、container-images 三个 Job 均已完成并成功；包括前端依赖审计、格式/类型检查、生产构建、后端 Ruff/pytest/迁移验证、镜像非 root 检查和 Compose 健康检查。
- 学生提交详情 API/schema 现返回评测服务明确标记为公开的 `public_message`，页面在安全状态区域展示该诊断信息；回归测试验证字段映射。隐藏测试输入和期望输出仍不返回。
- 该字段必须继续遵守 Runner 输出净化边界：不得包含密钥、环境变量、宿主机绝对路径、内部目录或其他敏感运行环境信息。不能将 Runner 原始 stderr 不经审查直接公开。
- PR #24 仍为 open/draft、`merged=false`；不得擅自合并。
- 真实 Runner 服务端、服务端 nonce 防重放、独立隔离执行环境及端到端安全验收仍未完成；真实 C++17 评测尚不可用。


## 2026-12-17 教师提交详情权限回归检查点

- 增加 `test_teacher_can_view_only_submissions_from_owned_assignments_and_contests`，分别验证教师可查看自己班级作业与自己创建比赛中的学生提交详情（含授权范围内的源代码快照），且其他教师无法读取对应提交详情。
- 本测试锁定 `_teacher_can_view` 的两条授权路径，避免后续详情页增强意外扩大跨教师数据访问范围。
- 最新代码提交：`75205104b705efd8fbd631bed0b11b388e5a0172`。
- 对应 CI run `49954609787`：backend、frontend、container-images 全部 success；后端 Ruff check/format 通过，`414 passed`（4 warnings），Alembic 全量迁移验证通过；前端格式/类型检查与生产构建通过；容器镜像非 root 检查和 Compose health checks 通过。
- PR #24 仍保持 open/draft、`merged=false`，不得擅自合并。


## 2026-12-17 文档与代码检查点最终验证

- 当前集成分支 HEAD：`825bf6da481a86ee4bc3a230ac6ab9bb4d8b2f2b`。
- 对应 CI run `49954980288`：frontend、backend、container-images 全部 `completed / success`。本次运行覆盖前述代码变更及 handoff/roadmap 文档更新；后端测试、Ruff、迁移验证、前端生产构建、镜像非 root 检查和 Compose 健康检查均通过。
- 最新代码功能验证基线仍为 `75205104b705efd8fbd631bed0b11b388e5a0172` / CI run `49954609787`：414 项后端测试通过（4 条非阻断警告）。
- PR #24 仍为 open/draft、`merged=false`。不合并，除非用户明确授权。


## 2026-12-17 比赛结束时间边界检查点

- 修正比赛排行榜统计时间窗：提交必须满足 `starts_at <= created_at < ends_at`；恰好发生在 `ends_at` 的提交不计入比赛成绩，与提交 API 的结束时刻拒绝规则保持一致。
- 增加排行榜回归测试，验证结束时刻提交不会增加总分或逐题提交次数。
- 代码提交：`a0f83665d89bf27d44ca8bb20bb1a96f0027b606`。
- 对应 CI run `49963306219`：frontend、backend、container-images 全部 `completed / success`；后端 Ruff 检查通过，`415 passed`（4 条非阻断 warning），PostgreSQL Alembic 全量迁移通过；前端依赖审计、格式/类型检查与生产构建通过；应用镜像非 root 检查及 Compose stack 健康检查通过。
- 该修复仅收紧比赛成绩统计边界，不改变比赛结束前的有效提交规则。
- PR #24 继续保持 open/draft、`merged=false`，不得擅自合并。
- 生产 Runner 服务端、服务端防重放存储、独立隔离执行环境和真实 C++17 端到端安全验收仍未完成。


## 2026-12-17 pytest 收集告警清理

- SQLAlchemy 的 `TestPackage` 模型类名以 `Test` 开头，pytest 在被测试模块导入时曾将其误识别为测试类，产生非功能性 collection warning。为模型声明 `__test__ = False`，明确其不是 pytest 测试类，不影响 ORM 映射。
- 修复后 Ruff check/format 均通过，pytest 输出从 4 条 warning 降为 3 条 warning；完整后端测试 `415 passed`，PostgreSQL Alembic 迁移通过。
- 最新代码提交：`0c6843941ab74b0ccee8b01c1f24c00314adc849`；CI run `49963993257`，frontend、backend、container-images 全部 `completed / success`，包含前端审计/构建、镜像 non-root 检查和 Compose health checks。
- 之前比赛结束时刻边界修复仍由 `a0f83665d89bf27d44ca8bb20bb1a96f0027b606` / run `49963306219` 全绿验证；结束时刻本身不计入排行榜。
- PR #24 仍保持 open/draft、`merged=false`，不得擅自合并。


## 2026-12-17 API 状态码弃用清理

- 将题目知识点校验相关的两个弃用状态常量 `HTTP_422_UNPROCESSABLE_ENTITY` 替换为 Starlette 当前推荐的 `HTTP_422_UNPROCESSABLE_CONTENT`；HTTP 状态码仍为 422，API 行为不变。
- 最新代码提交：`040384dddb3f1bc262a761a15186df8e5d321dee`；CI run `49964650838`，frontend、backend、container-images 全部 `completed / success`。后端 Ruff check/format 通过，`415 passed`，剩余 1 条上游 Starlette/httpx TestClient 弃用警告；PostgreSQL Alembic 迁移通过。前端审计/类型/生产构建、容器 non-root 检查与 Compose health checks 全部通过。
- 该改动不改变对外 API 的 422 响应语义。
- PR #24 仍保持 open/draft、`merged=false`，不得擅自合并。


## 2026-12-17 学生错题归档与复习闭环检查点

- 新增 `mistake_records` 数据模型和 Alembic revision `0011_mistake_records`：按学生隔离记录，submission 唯一约束保证重复加入幂等；状态限定为 `needs_review / reviewing / mastered / dismissed`；支持 2000 字以内复盘笔记、下次复习时间和最近复习时间。
- 学生 API：`GET /api/v1/learning/mistakes`（支持状态、submission 过滤与分页）、`PUT /api/v1/learning/mistakes/{submission_id}`（幂等加入本人失败提交）、`PATCH /api/v1/learning/mistakes/{mistake_id}`（更新状态/笔记/复习时间）、`DELETE`（移除本人归档）。拒绝成功提交、系统错误和其他学生的提交；所有查询按 actor 所有权过滤。
- 错题列表查询只选取必要列，不 hydrate `Submission.source_code`；响应只含题目摘要、公开 verdict、知识点和复习元数据，不包含隐藏测试输入/输出。
- 学生提交详情增加“加入错题本”入口；学习档案增加错题归档工作区，支持查看原提交、编辑复盘笔记、安排下次复习、标记已掌握/重新待复习和移出归档。所有写操作继续使用 CSRF token。
- 关键代码提交：模型 `6747d3d457df445e3331d46167b70e711596b606`、迁移 `ffb25e7b7f2a11a41532f317b9620c0f5a6ffc5a`、API `dcb54fe37cc1c70a6e1468eebd66a2c05171a3ec`、回归测试 `3c4a4f636ab87906bd97000c0ba32024c7d54884`、筛选与前端整合后的最新提交 `064909cdbba6bd2a26eea6c1c4537c7c72b20598`（学习档案页面提交 `d77de243d06068f7775c7658e2b13977b6f5d681`）。
- 最新完整 CI run `49966739042`：frontend、backend、container-images 全部 `completed / success`；后端 Ruff 通过，`419 passed`（1 条非阻断上游警告），PostgreSQL Alembic 全量迁移成功；前端审计、lint/typecheck/生产构建成功；容器 non-root 检查与 Compose health checks 成功。
- 仍未完成：基于多次提交的更细粒度错误原因分类、可证据追溯的薄弱知识点复习任务、阶段报告和教师班级分析。错题归档只保存学生明确选择的失败提交，不自动把少量错误推断成能力缺陷。
- PR #24 仍保持 open/draft、`merged=false`；不得擅自合并。生产 Runner、服务端防重放、独立隔离执行和真实 C++17 端到端安全验收仍未完成。


## 2026-12-17 错题归档分页与隐私边界补强

- 学习档案错题列表增加“加载更多”分页交互；API 的 limit/offset 和 submission/status 筛选均可用于逐页读取，不会在前端静默截断 200 条以上记录。
- 新增回归测试证明：不同学生分别归档自己的失败提交后，彼此列表互不可见；教师角色不能调用学生错题归档读写接口。
- 最新代码提交：`014928746c051286310643e7f2ee279ab2a0891b`；CI run `49967696284`，frontend、backend、container-images 全部 `completed / success`。后端 Ruff 通过，`421 passed`（1 条非阻断上游警告），PostgreSQL Alembic 全量迁移通过；前端审计、lint/typecheck/生产构建、容器 non-root 与 Compose health checks 全部通过。
- PR #24 继续保持 open/draft、`merged=false`；不得擅自合并。


## 2026-12-17 教师班级学习分析首版

- 新增 `GET /api/v1/teacher/classrooms/{classroom_id}/learning`，仅管理员或该班所属教师可访问；学生返回 403，其他教师对该班返回 404。
- 分析范围限定为该班作业提交和当前有效班级成员；只统计 active membership 且 active 的学生。按学生统计完整提交总数、待评测、系统异常，并对最近 500 条学生可见终态评测计算知识点表现；至少 3 次有效评测才给出复习信号，系统错误不进入知识点分析。
- 返回每位学生知识点表现、评测 verdict 分布和近期失败提交摘要；SQL 只选择必要字段，不加载学生源代码。聚合使用批量查询，不按学生逐条查询。
- 新增教师班级学习分析页面，并在班级列表提供入口；显示提交统计、知识点信号、失败评测及原提交链接。页面说明分析信号仅代表有限评测证据。
- 回归测试覆盖指标计算、系统错误/待评测分离、无提交学生、跨教师所有权、学生拒绝访问、SQL 不读取 source_code 和 inactive membership 过滤。
- 最新代码提交：`dd6165f19dfaaaf76b7d7a4df5de33de3d4beff2`；CI run `49969960000`，frontend、backend、container-images 全部 `completed / success`；后端 Ruff 通过，`422 passed`（1 条非阻断上游警告），Alembic 迁移验证通过，前端 lint/typecheck/生产构建、镜像 non-root 与 Compose health checks 均通过。
- 后续仍需扩展教师班级阶段报告、按课程知识点进度分析、教师复盘和建议证据追溯；当前信号不应被解读为学生能力定论。
- PR #24 继续保持 open/draft、`merged=false`；不得擅自合并。

## 2026-12-17 教师班级学习分析验证补记

- 首次验证发现 SQL 查询捕获测试使用大写 `FROM` 与 `statement.lower()` 比较，导致测试监听器未捕获查询；已修正为小写 `from submissions`，仅修复测试断言，不改变 API 行为。
- 当前分支最新提交：`b70e34e61b8fb8c606395a28b0205887e2171fee`。CI run `49970316863` 的 frontend、backend、container-images 三个 Job 均为 `completed / success`；后端测试、Alembic 迁移验证、前端生产构建、容器 non-root 检查与 Compose health checks 均通过。
- PR #24 仍为 open/draft、`merged=false`；继续禁止擅自合并。

## 2026-12-17 班级学习分析 500 条窗口边界回归

- 新增回归测试：为学生生成 501 条终态提交，确认总提交数仍为 501、分析数严格限制为最近 500 条、`analysis_limit_reached=true`；窗口外最旧失败记录不会进入知识点统计或近期失败列表，最近 500 条全部通过时知识点信号为稳定。
- 测试提交：`ffbccac43d31321a6dd14897f5a765c5dc624420`；格式修正提交：`c31498f8e07e0ddd52b274a2a3dc5bda3c95b40d`、`916c6d4dfcc1b42d3285b847cb48cfbe4be733fc`。
- 最终验证提交 `916c6d4dfcc1b42d3285b847cb48cfbe4be733fc` 对应 CI run `50012982086`：frontend、backend、container-images 全部 `completed / success`；Ruff 通过，后端 `423 passed, 1 warning`，Alembic 全量迁移通过，前端生产构建通过，镜像 non-root 检查与 Compose health checks 通过。
- PR #24 仍为 open/draft、`merged=false`，不得擅自合并。生产 Runner、服务端 nonce 防重放、独立隔离执行和真实 C++17 端到端安全验收仍是学生正式使用前的强制门槛。

## 2026-12-17 班级学习分析成员状态过滤补强

- 教师班级学习分析回归测试补充：班级成员即使 membership 仍为 active，只要用户账号 `is_active=false`，也不得出现在教师学习汇总中；与已退出 membership 过滤共同锁定当前有效学生范围。
- 最新代码提交 `3d12a07dbc62a9170685ac9e8e01168bbc15c68a` 对应 CI run `50013453066`：frontend、backend、container-images 全部 `completed / success`；Ruff 检查通过，后端 `423 passed, 1 warning`，Alembic 迁移、前端生产构建、容器 non-root 检查和 Compose health checks 全部通过。
- PR #24 继续保持 open/draft、`merged=false`。学生正式使用前仍必须交付并独立验收生产 Runner 与安全隔离执行环境。

## 2026-12-17 教师班级学习分析筛选体验

- 教师班级学习分析页新增学生姓名/用户名即时搜索，以及按知识点信号筛选（建议复习、数据不足、近期稳定）；“数据不足”同时包含尚无有效知识点记录的学生，避免无提交学生被筛选遗漏。
- 筛选只影响当前页面展示，不改变服务端授权、分析口径或原始统计；显示筛选后人数与班级总人数。
- 前端代码提交 `412bc9e6dccbb808f3b3b6fcc2d9160c060c95ad`，后续边界修正提交 `0b6439835c3dcf7aff0a57e3f3ae82db31fb40e5`，样式提交 `28dce40f006708687071b4239041b31ca9dda272`。最终 CI run `50014415766` 对应最新代码提交：frontend、backend、container-images 全部 `completed / success`；后端 `423 passed, 1 warning`，前端格式/类型检查和生产构建成功，容器 non-root 与 Compose health checks 成功。
- PR #24 仍保持 open/draft、`merged=false`，不得擅自合并。

## 2026-12-17 最新交接校准（教师学习分析筛选与成员边界）

- 当前集成分支：`feat/mvp-integration`；PR #24：open/draft、`merged=false`，明确不得擅自合并。
- 当前分支 HEAD：`986b893898b9b95e80a0ba020190608650d8fae7`。最新 CI run `50014909679` 对应此 HEAD，frontend、backend、container-images 三个 Job 全部 completed/success；后端 Ruff 检查通过，`423 passed, 1 warning`，Alembic 迁移、前端生产构建、镜像 non-root 与 Compose health checks 均通过。
- 教师班级学习分析现在排除已退出班级成员和已停用账号；教师页面支持按学生姓名/用户名搜索，并按知识点信号筛选。数据不足筛选同时包含没有任何有效知识点记录的学生。
- 500 条分析窗口边界回归仍有效：仅最近 500 条学生可见终态评测参与知识点分析，待评测和 system_error 不挤占窗口，完整提交数仍单独统计。
- 当前学习分析仍是证据摘要，不是学生能力结论；教师阶段报告、长期趋势、赛后复盘和可追溯教学建议仍待开发。
- 正式学生代码评测的强制阻塞项没有变化：生产 Runner 服务端、服务端 timestamp/nonce 防重放、独立隔离执行环境、真实 C++17 端到端和安全对抗验收均未完成。API/Worker 不得本机执行学生代码；不得把队列入队描述成代码已评测。
- 本交接记录已同步至上述 HEAD；后续提交必须以对应 SHA 的 CI 结果为准，不沿用旧 SHA 的验证结论。

## 2026-12-17 教师知识点信号证据追溯开发

- 教师班级学习分析每个知识点增加 `evidence_submission_ids`，最多返回 5 条最新的支持性评测提交 ID，按 `created_at DESC, id DESC` 确定顺序；证据仅来自本班作业、当前有效学生和最近 500 条终态分析窗口。
- 教师页面在每个知识点下显示“查看评测”链接，直接打开对应提交详情，便于教师核查汇总信号背后的真实评测记录。
- 后端测试覆盖证据属于该学生、ID 不重复、500 条窗口中只返回最新 5 条且排序确定；前端类型与链接同步更新。
- 相关提交：API `024fc688faaa06c9de7d2687b640e9055e81aa90`，基础回归 `70815f966aaca7abdc5e5d0292c968ce9d567cb1`，前端 `2a86c39f4850e2a9be0e57fa379296e620127d90`，窗口排序回归 `48cb4f7626655edef9f1dc7ab6172521761d6eb9`，路线图 `bf70e388e240fefb52f77aa78bc2262a4ee5dd75`。
- 当前 HEAD 及最终 CI 结果需在本文件更新提交后重新核验；不得引用中间提交的取消运行作为验证结果。
- PR #24 继续 open/draft、未合并。生产 Runner 服务端、服务端防重放、独立隔离执行和真实 C++17 端到端安全验收仍是学生正式使用前的强制门槛。

## 2026-12-17 教师知识点证据链最终验证

- 证据链功能代码包括：API `024fc688faaa06c9de7d2687b640e9055e81aa90`；回归测试 `70815f966aaca7abdc5e5d0292c968ce9d567cb1`；前端证据链接 `2a86c39f4850e2a9be0e57fa379296e620127d90`；最近 5 条证据顺序测试 `48cb4f7626655edef9f1dc7ab6172521761d6eb9`；错误状态范围修正 `ae1b3ad5b1d0455f5ca261f60d0dc7e828add7c3`；证据上限常量 `50cfeaf246e9ae1aaa4b49fc4e6ccca8cd1c8e5a`。
- API 文档已更新：`docs/API_MVP.md`，说明教师班级学习接口、有效成员口径、500 条终态窗口及最多 5 条证据 ID 的权限范围。
- 最新完整验证 HEAD：`a0c1a561b20e63bdca25e24c49a41b8579e963cc`，CI run `50018178382`：frontend、backend、container-images 三个 Job 全部 completed/success；后端 Ruff check/format 通过，`423 passed, 1 warning in 61.41s`，Alembic 迁移验证通过；前端检查/生产构建与容器镜像/Compose 验证通过。
- 当前 PR #24 仍 open/draft、`merged=false`；不合并，除非用户明确授权。上述 CI 验证的是 `a0c1a56...`；本交接文档的后续提交仍需自己的 CI 验证。
- 正式学生代码评测的安全阻塞未改变：生产 Runner 服务端、服务端防重放、独立隔离执行环境、真实 C++17 端到端及安全对抗测试尚未完成。


## 2026-12-17 教师班级学习趋势开发检查点

- 在教师班级学习分析基础上新增每日趋势 API：`GET /api/v1/teacher/classrooms/{classroom_id}/learning/trend?days=30`，`days` 仅允许 7–90；按 UTC 自然日返回连续日期序列，空白日补零。
- 指标限定为本班作业和当前有效班级成员，分开统计提交总数、已完成终态、通过、学生失败、待评测、系统异常及每日活跃学生数；不读取 source_code。访问控制沿用教师班级所有权与管理员权限，学生角色禁止访问。
- 教师班级学习分析页面新增 7/30/90 天周期切换与逐日趋势摘要。
- 新增后端回归测试覆盖统计口径、时间窗外记录、停用账号排除、空白日期、周期参数校验、跨教师 404 与学生 403。
- 本轮相关代码提交：API `8e0e6e60c5ef008202e3e675903ee8c47b1e40b6`，测试 `35da1a3dd937d140860dd3f5f4b571d52784e7e4`，前端 `fecc75b708fedbd8c6434b0dca2ac3d45d27cd2b`，查询格式修正 `3d23996582b438b550ce34faf8350a73690ff88a`；API 文档 `0a13fa2a7c9ee9fa27c37ae0bf5b675c106f0ba8`，路线图 `ecedfb06a79db8e312d7b7268f4362985eefe419`。
- 上述提交已推送到 `feat/mvp-integration`；最终 CI 结果尚未从 GitHub Actions 确认，不能标记为通过。待 CI 完成后更新本节并记录准确 HEAD 与 run。
- PR #24 仍必须保持 open/draft、`merged=false`；不得擅自合并。
- 生产 Runner 服务端、服务端 timestamp/nonce 防重放、独立隔离执行环境、真实 C++17 端到端和安全对抗验收仍是学生正式使用前的强制门槛；API/Worker 不得在本机执行学生代码。


## 2026-12-17 学生课程学习进度交接

- 新增 `lesson_progress` 持久化模型和 Alembic 迁移 `0012_lesson_progress`；唯一约束为 `(user_id, lesson_id)`，课程 ID 长度受数据库约束，完成时间由数据库生成。
- API：`GET /api/v1/lessons/me/progress` 只返回当前用户记录；`PUT /api/v1/lessons/{lesson_id}/progress` 只接受已发布课程目录中的 lesson ID，重复调用幂等；`DELETE /api/v1/lessons/{lesson_id}/progress` 只删除当前用户自己的完成标记，重复删除幂等。
- 学生课程详情页新增“标记本课已完成/撤销完成标记”；课程列表显示已完成状态和“复习本课”入口。课程内容读取仍只读，状态写入遵守既有 CSRF/Origin 保护。
- 新增测试覆盖：初始空列表、完成写入、重复写入不重复、进度列表、撤销和重复撤销、未知 lesson 404、跨用户读取/删除隔离。
- 主要代码提交：模型 `6710f49ca63a761de5014a12a7f8319dd393cf52`；迁移 `d3cb066b318fd1c7abe2343348089edc27a6a76d`；API `7225b473523a6c915496026ee2faaa1cb03d7554`；路由路径修正 `7f330f08debdea1720acf048ac4e69ba034a0ca6`；测试 `d108f11716f298aaf0891372b207c3dabe2796a3`；详情页 `ee825747e77b3929267b684ed29f6bf4510ec1a6`；课程列表 `743cfbc97f07963c4e109ceeff823780ea03703f`；格式修正 `79015ca6992a889c5c42a85b470d2f09738389ae`、`803234af75c41407665389f0e18b025785afc1bf`。
- 功能代码验证 HEAD `803234af75c41407665389f0e18b025785afc1bf`，CI run `50021709937`：frontend、backend、container-images 全部 completed/success；后端 `426 passed, 1 warning`，Ruff、Alembic 迁移、前端生产构建、容器 non-root 与 Compose health checks 全部通过。
- API 文档提交 `28bc5aed8688557d15a7803383632b7dd5df489f`，路线图提交 `0f8ddfb7b32ab1ea5f208c41e34cc38b0244f243`；这两个文档提交之后的 CI 仍需单独确认，不得直接沿用功能代码 HEAD 的验证结论。
- 下一阶段：把课程完成记录纳入学生学习档案总览；增加教师按班级/学生查看课程完成率的授权汇总；继续建设阶段报告、复习任务和知识点掌握证据链。
- PR #24 继续保持 open/draft、`merged=false`，不得擅自合并。正式学生代码执行仍必须等待生产 Runner、服务端防重放、独立隔离执行环境、真实 C++17 端到端及安全对抗验收。


## 2026-12-17 学生与教师课程完成档案联通

- 学生学习档案 API `GET /api/v1/learning/profile` 新增 `total_lesson_count`、`completed_lesson_count`、`lesson_completion_rate`；只计入当前已发布课程目录和当前用户自己的进度记录。
- 教师班级学习摘要 API 新增同样的课程完成指标，按本班当前有效学生汇总；不允许跨教师/跨班查询，不读取课程源代码或学生提交源代码。
- 学生学习档案页新增课程完成统计卡片；教师班级分析页新增逐学生课程完成比例。
- 新增/扩展测试验证学生与教师视角的课程进度隔离、计数准确性，并保留既有评测知识点证据链。
- 主要提交：学生档案 API `f22a8a03b7f13dd9e3a4032fee3ca6ca87e8a995`，学生档案测试 `9e4d8ce929cd961bc4416bd7f94364b595fcd6cc`，学生档案前端 `007bcef6ff9a88056c90aff5e5dda49d5aa3b34d`，教师摘要 API `fd07d11f8948935b073df4f93a4d99b9fad02a9c`，教师页面 `9892a4b32a38abf07ec75563d71e0216ac1d31dd`，教师测试 `5ac7db59374e2b03abf6255e567190670be0622f`。
- 完整功能验证 HEAD `5ac7db59374e2b03abf6255e567190670be0622f`，CI run `50023003873`：frontend、backend、container-images 全部 completed/success；后端 `426 passed, 1 warning`，Ruff、Alembic、前端生产构建、容器 non-root 与 Compose health checks 全部通过。
- 本次文档提交：API `e5ad60d66808e68a546be3e727614294128a4d1e`，路线图 `2870e387ad6dce1d042ea875663fa16434de1551`；交接文档本次提交之后的 CI 仍需单独确认。
- 后续优先：教师班级课程进度的可视化和按章节汇总、错题到期复习队列、课程知识点与练习题完成情况关联；独立 C++17 Runner 和安全隔离仍是学生真实代码评测的阻塞项。


## 2026-12-17 教师班级课程进度阶段汇总

- 新增教师课程进度汇总接口：`GET /api/v1/teacher/classrooms/{classroom_id}/learning/curriculum`，仅班级所属教师或管理员可访问；其他教师返回 404，学生角色被拒绝。
- 统计范围仅限当前 active membership 且账号 active 的班级学生，以及当前已发布课程目录。返回全班总体完成率、按课程阶段聚合的完成率、完成该阶段全部课程的学生数，以及每节课的完成人数/比例；不返回学生逐课明细或 source_code。
- 空班级返回完整课程阶段结构与 0 值，不产生除零错误；课程完成标记只代表学习进度记录，不代表已掌握知识。
- 教师班级学习分析页面新增课程体系完成情况区域，展示各阶段和单课进度，与原有逐学生课程完成统计互补。
- 回归测试覆盖在班学生聚合、已退出成员和停用账号排除、阶段/单课完成率、空班级零值及跨教师访问隔离。未新增数据库迁移，复用既有 `lesson_progress` 记录。
- 当前验证 HEAD：`a6599d083465695cf43997106458a5f3c71cb94e`；CI run `50034249196`，backend、frontend、container-images 全部 `completed / success`；后端 Ruff 检查/格式检查通过，`428 passed, 1 warning`，PostgreSQL Alembic 全量迁移验证通过，前端格式/类型检查与生产构建通过，镜像 non-root 与 Compose health checks 通过。
- PR #24 仍保持 open/draft、`merged=false`；不得擅自合并。生产 Runner 服务端、服务端防重放存储、独立隔离执行环境和真实 C++17 端到端安全验收仍未完成。


## 2026-12-17 教师逐学生课程进度明细

- 新增 `GET /api/v1/teacher/classrooms/{classroom_id}/learning/curriculum/students/{student_id}`，仅班级所属教师或管理员可查看当前有效在班学生的逐课完成标记和时间；已退出班级、账号停用或非本班学生均返回 404，学生角色访问返回 403。
- 教师班级学习分析页新增按需加载的“查看逐课进度”入口，展开后显示课程标题、课程阶段、lesson ID、是否完成及完成时间；关闭后可再次展开，已加载明细在当前页面缓存。
- 接口只读取当前学生自己的 `lesson_progress` 与已发布课程目录，不读取提交源码、评测记录或其他学生进度；没有新增数据库迁移。
- 回归测试覆盖逐课完成时间、在班学生访问、已退出/停用成员拒绝、跨教师隔离和学生角色拒绝。
- 最新代码验证 HEAD：`4604969a0d2e497f7a272303569440881ca3d78e`；CI run `50035593904`：backend、frontend、container-images 全部 completed/success；后端 Ruff 检查/格式检查通过，`429 passed, 1 warning`，PostgreSQL Alembic 全量迁移验证通过，前端格式/类型检查与生产构建通过，镜像 non-root 和 Compose health checks 通过。
- PR #24 仍保持 open/draft、`merged=false`；不得擅自合并。生产 Runner 服务端、防重放存储、独立隔离执行环境和真实 C++17 端到端安全验收仍未完成。


## 2026-12-17 学生错题复习队列概览

- 新增 `GET /api/v1/learning/mistakes/summary`，仅学生本人可访问，返回错题归档总数、待复习/复习中/已掌握/暂不复习分类，以及到期、逾期、未安排日期的待复习数量。
- 到期统计只包括 `needs_review` 与 `reviewing` 状态；`due_count` 为计划时间不晚于当前 UTC 时间的记录，`overdue_count` 是其中严格早于当前时间的子集；未安排日期单独统计。已掌握和暂不复习不进入复习队列。
- 学生学习档案新增复习队列卡片，可跳转错题归档区。摘要只返回聚合数量，不读取或暴露源代码，也不依赖前端分页条数推算总数。
- 回归测试覆盖各状态数量、到期/逾期/未安排口径、跨学生数据隔离及教师角色拒绝访问。
- 最新代码验证 HEAD：`4a3b8ba8420b014a2c55d0977d5f670d10985093`；CI run `50037092033`：backend、frontend、container-images 全部 completed/success；后端 Ruff 检查/格式检查通过，`430 passed, 1 warning`，PostgreSQL Alembic 全量迁移验证通过，前端格式/类型检查和生产构建通过，镜像 non-root 与 Compose health checks 通过。
- PR #24 仍保持 open/draft、`merged=false`；不得擅自合并。生产 Runner 服务端、服务端防重放存储、独立隔离执行环境和真实 C++17 端到端安全验收仍未完成。


## 2026-12-17 错题复习队列即时刷新

- 学生在错题归档区修改复习状态、复盘日期或移出归档后，学习档案会重新请求服务端复习队列摘要，避免页面卡片继续显示修改前的到期/逾期数字。
- 摘要仍以服务端全量个人归档聚合为准，不通过前端当前加载的分页记录推算；请求失败时保留原统计并显示刷新错误。
- 最新代码 HEAD：`afe77caeacf8837f977dfc594d21f6075345d4e2`；CI run `50038028085`：frontend、backend、container-images 全部 completed/success；后端 `430 passed, 1 warning`，Ruff、PostgreSQL Alembic 迁移、前端生产构建、容器 non-root 和 Compose health checks 全部通过。
- PR #24 保持 open/draft、`merged=false`；不得擅自合并。


## 2026-12-17 Runner 网关认证验证器检查点

- 新增独立 Runner 网关请求验签原语：校验专用身份格式、至少 32 字节共享密钥、HTTP 方法、原始请求目标、请求体大小、时间戳窗口、128-bit nonce 和 HMAC-SHA256 签名。
- 验签覆盖方法、完整 path/query、timestamp、nonce 和原始 body；验签成功后通过 Redis `SET NX EX` 原子领取 nonce。Redis 不可用时 fail closed；重复 nonce 被拒绝。
- 新增客户端/服务端签名格式互操作回归测试，验证 HTTPRunner 生成的认证头可由服务端验证器接受，并覆盖篡改请求、过期时间戳、无效 nonce、请求体上限和 replay-store 故障。
- 最新提交 `827fa26bd607307661e044308297db27d496db5a`，CI run `50039573860`：backend、frontend、container-images 三个 Job 全部 success；Ruff 检查/格式检查通过，后端 `451 passed, 1 warning`，PostgreSQL Alembic 迁移、前端依赖审计/格式/类型/生产构建、容器 non-root 与 Compose health checks 均通过。
- 当前实现仍是可复用的认证验证原语，不是已部署的 Runner HTTP 服务端；生产服务端路由、凭据配置与轮换、持久化 replay store 运维、独立沙箱监督器、隔离主机对抗测试和真实 C++17 端到端验收仍未完成。不得据此开放学生代码执行。
- PR #24 继续保持 open/draft、未合并；未经用户明确授权不得合并。


## 2026-12-18 教学试用交付与课程分级入口

- 新增 `docs/TEACHING_PILOT_RUNBOOK.md`，说明 Windows + Docker Desktop 本机教学试用的分支同步、环境变量、启动迁移、管理员初始化、账号创建、课前冒烟测试、课堂流程和安全边界；README 已链接该手册。
- 手册明确当前只适合单机内部试用：Compose 端口绑定 localhost；不得把它当作公网/局域网部署；提交只进入持久化队列，未部署 Runner，不执行 C++17；`ALLOW_PROBLEM_PUBLICATION=false` 必须保持默认关闭。修正了数据库连接配置说明：Compose 内部连接串由 `POSTGRES_*` 变量构造，示例 `DATABASE_URL` 仅供 Compose 外运行后端时参考。
- 课程列表此前固定请求 `stage=beginner`，学生无法从课程页面切换 NOI 三个级别。现在一次读取已发布课程目录与本人进度，提供入门级/提高级/NOI 级筛选、每级课程数量和无已发布课程时的明确空状态；不会把尚未发布的课程伪装成已开放内容。
- 最新功能与手册校验 HEAD：`184269f62a72646dcc95b1d55db5c3e36c2c0508`；CI run `50201195824`（run #1326）frontend、backend、container-images 全部 completed/success。前端依赖审计、格式、类型检查和生产构建通过；后端 Ruff 通过，`460 passed, 1 warning`，PostgreSQL 从空库完整执行 Alembic 迁移至 `0012_lesson_progress`；Docker Compose 配置、可选 judge-worker profile、应用镜像 non-root 检查及 db/redis/api/web 健康检查全部通过。
- 该 CI 是 GitHub 托管环境验证，不等于用户本机已完成启动冒烟测试；需要用户本机实际运行手册步骤后才能确认本地环境可用。
- PR #24 仍保持 open/draft、`merged=false`，未经用户明确授权不得合并。生产 Runner 服务端、服务端防重放部署、独立隔离执行环境、对抗测试和真实 C++17 端到端仍未完成；不得开放真实学生代码执行。


## 2026-12-18 自主推进与合并授权更新

- 用户最新明确授权：OJ 开发可全速自主推进，PR 合并无需再次询问，由助手根据完整验证与风险自行决定。此授权取代本文件更早日期的“PR #24 不得合并”历史指令；历史检查点原样保留，不再作为当前约束。
- 本次检查时 PR #24 仍 open/draft，目标分支 `feat/first-curriculum-lesson`，head `ae503202a4a00ba6808576767f70ea768bc17739`。CI run `50216153899` 全部 success：后端 473 passed、1 warning；前端与容器镜像任务通过；Alembic 全量迁移及 Compose 健康检查通过。
- 本次新增并发存储修复使用 POSIX `flock` 串行化同 digest 发布；有效对象存在时只复用，不再替换，防止读取中的 inode 链接数瞬间变为 0。另对题目测试包上传、审核、送审和发布状态转换统一加锁并在锁内重新校验，防止并发请求绕过版本状态门禁。上述改动均由最新 CI 覆盖。
- 仍未实现生产 Runner 服务端、独立沙箱监督器和可验收的真实 C++17 执行环境；不得开放真实学生代码执行或题目发布。


## 2026-12-18 PR #24 合并与后续分支

- 用户已明确授权助手自主决定合并。PR #24 在最新 HEAD `e8f5c602799c3febf4fb09dcb37e03a591123268` 完整 CI run `50216498968` 全绿后，已标记 ready 并合并至 `feat/first-curriculum-lesson`。合并提交 `a294794c674983efbf939d6c6a363c43416f2d45` 的 CI run `50216854507` 也全部 success；后端 473 passed、1 warning。
- 后续工作分支：`feat/mvp-post-merge-hardening`，从合并提交建立。当前 HEAD `95f6b16160f0045fbd8cd40862cfcef3f28c88ab`，CI run `50217365323` 全绿；后端 474 passed、1 warning。
- 本轮新增比赛时序加固：提交 `created_at` 绑定服务端准入时间；比赛题目编排、排期、报名和邀请对 contest 行加锁；报名记录保存准确接收时间；精确覆盖 starts_at 的拒绝边界。
- 仍未实现生产 Runner 服务端、独立沙箱监督器和可验收的真实 C++17 执行环境；`ALLOW_PROBLEM_PUBLICATION=false` 必须保持。


## 2026-12-18 最新 CI 与 Runner 能力边界复核

- 当前功能代码基线 `95f6b16160f0045fbd8cd40862cfcef3f28c88ab` 的 CI run `50217365323` 全部 success，后端 `474 passed, 1 warning`；交接、项目状态与教学试用手册更新后的文档 HEAD `d3563f892949bbf7a410b19ee0bfe76a1fdfc042` 对应 run `50218029471` 也全部 success。
- `backend/app/runner_gateway_auth.py` 已包含 HMAC request verification 和 Redis nonce claim primitives；尚无生产 Runner HTTP server、身份/密钥运维集成或独立隔离执行环境。不要将可复用原语表述为已上线的 Runner。
- PR #24 已关闭并合并，合并提交 `a294794c674983efbf939d6c6a363c43416f2d45`。后续工作在 `feat/mvp-post-merge-hardening` 分支进行。

- 最新交接文档提交 `d3563f89` 的 CI run `50218029471` 全部 success，后端 474 passed、1 warning；当前无需再依赖旧的 PR #24 draft/open 状态记录。

## 2026-12-22 到期复习与课程题库映射交接

- 到期错题队列与课程配套题库映射已验证于 PR #68 对应分支；PR #68 仍 open/draft，尚未合并。
- 课程题目映射查询使用数据库子查询选取每题最新已发布版本，只读取题目 ID、slug、标题、难度、标签和知识点 ID；最新版本更改知识点后，旧版本映射不再使题目显示在课程练习区。
- 最新 CI run `50959296633`（run #1944）frontend、backend、container-images 全部 success，包含后端测试、Ruff、PostgreSQL Alembic 迁移、前端生产构建、镜像 non-root 和 Compose health checks。
- PR #68 head 相对 base ahead 14、behind 36，GitHub 报告 mergeable=false。必须基于目标分支最新提交进行安全集成，保留目标分支后续比赛时序、Problem memory limit 等已有变更；不得强制合并或覆盖。
- 教师题目草稿页已有 NOI 知识点选择，发布仍受测试包完整性验证、独立审核及 Runner 发布门禁控制。学生真实 C++17 代码执行仍需生产 Runner、独立隔离、资源限制、网络/文件系统约束、服务端防重放部署及对抗验收。


## 2026-12-22 PR #69 合并完成与集成验证

- 由于原 PR #68 基于落后 36 个提交的旧分支，未强制合并；已将功能变更重新集成到目标分支最新 HEAD `9d8c39b3ab8efa67c4bcd275009624d694b752fa`，新建 PR #69。
- PR #69 `feat/review-queue-lesson-practice-integration` → `feat/first-curriculum-lesson`，在合并前确认 `mergeable=true`，并通过最新 HEAD CI run `50960114211`（run #1947）：frontend、backend、container-images 全部 completed/success；后端 `478 passed, 1 warning`，Ruff、PostgreSQL Alembic 迁移、前端依赖审计/格式/类型/生产构建、镜像 non-root 与 Compose health checks 全部通过。
- PR #69 已标记 ready 并 squash merge；合并提交 `b2c5a25042afadea08a0209cd949182ddf9478ab`。PR #68 已关闭并注明由 PR #69 替代，不存在功能丢失。
- 本轮已完成：个人错题到期队列服务端筛选与前端筛选；课程详情按精确 NOI 知识点映射已发布题目；只选每题最新已发布版本，避免旧版本标签造成错误匹配；API/前端/测试/路线图同步更新。
- 合并提交的后续 CI run `50960490903`（run #1948）已排队/待确认；后续以合并提交 CI 最终状态为准。
- 下一优先级：教师端题目列表显示当前版本的知识点映射和审核状态；阶段学习报告/长期趋势；持续完善课程与练习题的经核验映射。学生真实 C++17 代码执行仍受生产 Runner、独立隔离、资源/网络/文件系统限制、防重放部署和对抗测试强制门禁约束。


## 2026-12-22 教师题目审核状态可视化

- 教师题目列表增加当前可见版本状态、测试包校验状态和独立审核状态；与最新版本和知识点映射在同一窗口函数查询中获取，不增加逐题 N+1 查询。
- 审核元数据仅返回给教师/管理员；学生响应中的版本审核、测试包及独立审核字段均置空。
- 教师页面明确区分草稿/审核中/已发布、测试包校验状态、独立审核状态；缺少测试包或审核时明确提示，不误报为通过。
- 回归测试覆盖状态字段、学生信息隔离和版本查询次数；本轮功能 CI 尚待运行完成后补记。
- Runner 生产服务、独立隔离沙箱及对抗验收仍未完成；本改动不改变发布门禁。


## 2026-12-22 教师题目审核状态功能 CI 结果

- 功能提交：`4e678b61d8b013c12186861d0e1e54d7d4a6571b`；测试格式修复提交：`fe05e207ac429dc284f4dcf99ee743bc3080546a`。
- CI run #1953（`50962334919`）因测试夹具的 Ruff 格式检查失败；已按 Ruff 输出修正。该失败不是业务测试失败。
- 修复后 CI run #1954（`50962506149`）frontend、backend、container-images 全部 success；后端 `478 passed, 1 warning`；Ruff 检查/格式、前端检查和生产构建、PostgreSQL 迁移、Docker 镜像与 Compose 健康检查通过。
- 当前教师题目状态功能通过 CI。PR #20 仍为 draft，包含 74 节入门课程内容，未合并；后续应继续课程内容审查和逐课配套练习验证，不能仅凭编译通过就认定教学内容全部审校完成。
- 下阶段：审查课程内容的知识准确性、讲解完整性、示例边界与洛谷题目映射；并继续完善班级阶段学习报告。生产 Runner 与隔离沙箱仍为开放真实代码评测的强制门槛。


## 2026-12-22 最新 CI 与入门课程覆盖审查

- 教师题目审核状态实现及文档修复后的最新 HEAD `fd340bcef86e9902ffc01af155b546fd2b811f7d` 对应 CI run #1956（`50962945001`）frontend、backend、container-images 三个 Job 全部 completed/success；前端格式/类型检查和生产构建、后端 Ruff/测试/迁移验证、Docker Compose 配置、镜像 non-root 和健康检查全部通过。
- 对 PR #20 的 74 节入门课程进行了大纲覆盖核对。依据 CCF《全国青少年信息学奥林匹克系列竞赛大纲（2025 年修订版）》第 15–17 页，当前课程目录/模块至少缺少：高精度整数加法、减法、乘法；高精度整数除以单精度整数；简单区间动态规划。不能将“数值处理”“一维 DP”或“基础背包”视为已覆盖上述独立知识点。
- 新增 `docs/LESSON_COVERAGE_AUDIT.md`，记录官方来源、已验证自动化范围、明确缺口和 PR #20 的发布门槛。该审查说明当前 74 节课程是已验证的课程初稿，不是完整覆盖大纲的最终版本。
- PR #20 继续保持 Draft，不因 CI 全绿而自动标记 Ready 或合并。后续先补齐高精度整数运算（含单精度除法）与简单区间 DP，再做逐课内容、练习题和教师试讲审查；洛谷题号未核验前继续留空。
- 学生真实 C++17 代码执行仍受生产 Runner 服务端、独立隔离执行环境、资源限制、网络/文件系统边界、防重放部署和对抗验收的强制门槛约束。


## 2026-12-22 课程覆盖补齐与 CI 待验证

- PR #20 仍为 Draft，最新 head: `928db04834ebc07945b53931b78e0f2f7c2db41a`；入门级课程现为 76 节。
- 新增高精度整数运算课程（官方印刷页码 15、16）和简单区间动态规划课程（第 17 页）；课程目录、导入注册、前后导航和目录顺序测试均已更新。
- 修正进制与数制、初等代数与几何、初等数论、取整与模运算、GCD、筛法等 6 个课程来源页码为第 17 页。
- 课程来源页测试已改为要求目录知识点页码包含在课程来源页数组中，支持一节课覆盖跨页知识点；高精度课程明确标注 `[15, 16]`。
- 更新课堂学习汇总、学生学习档案的课程总数与完成率测试期望为 76；更新数字处理/高精度、背包/区间 DP 的课程前后导航断言；区间前缀和公式统一空格格式。
- 复核新增算法示例：高精度加法进位、减法借位、乘法循环进位、单精度除法余数不变量；相邻石子合并区间 DP 样例结果为 19，三堆练习最优总代价为 9。
- 最新 GitHub Actions 检查：旧 head `25eb8574` 的后端测试曾失败，已据日志修复总课程数、来源页、导航和公式断言；后续修复提交 `928db048` 尚未关联到新的 workflow run，不能宣称最新代码 CI 通过。当前可见旧 run #1975 的前端和容器检查通过，后端因旧测试断言失败；不得将旧 run 结果当作最新 head 验收。
- PR 描述已同步为 76 节，并明确说明最新变更等待新 CI。PR 继续保持 Draft，待当前 head 的完整 CI 通过和教师审校后再考虑 Ready。


## 2026-12-22 合并后交接补充

- 状态更正：本次实际集成的是 PR #69（不是旧记录中的 PR #68）。PR #69 已合并，merge commit 为 `b2c5a25042afadea08a0209cd949182ddf9478ab`；PR #68 已关闭且未合并，不应再作为当前集成入口。
- 已合入：学生错题到期队列筛选与学习档案切换；课程详情按精确 NOI 知识点 ID 展示最新已发布版本的配套题目；无匹配题目时显示明确空状态。
- 测试随 PR #69 合入，覆盖 due-only 排序/分页/状态组合与学生数据隔离，以及课程题目最新版本、知识点精确匹配和草稿过滤。
- CI：PR 原始 head 的 run #1944 成功；merge commit 对应 run #1948 cancelled。项目状态文档提交 `7f77a66d10fba9c4d281fca2170e65958bec88af` 后，尚未检索到该提交的 push workflow run。不要把以上结果表述为当前目标分支 CI 全绿。
- 后续执行原则：减少重复状态查询；每个开发批次集中完成实现、针对性测试、一次 CI 核验，并立即把提交 SHA、测试/CI 结果及未完成项写回本文件和 `docs/PROJECT_STATUS.md`。学生代码执行与题目发布门禁继续保持关闭，直到独立 Runner 安全验收完成。


## 2026-12-22 main 集成后的开发交接

- 当前主线已进入 `main`：PR #71 合并提交 `f0ca576be7fb63d525fff0e3ac2be14cd29302a4`。PR #71 使用 main 为第一父提交、平台集成分支为第二父提交的真实合并提交；保留 main 原有提高级课程、竞赛计分与 Runner Gateway 变更。
- 认证与课程主栈已依赖顺序合并：PR #20、#19、#18、#15、#14、#13、#12、#11、#10、#9、#8、#6、#5、#4、#3。旧冲突型草稿 PR #70 已关闭，不再作为集成入口。
- 最新 main 合并提交 CI run #2045 全绿：后端 548 passed、1 warning；前端 lint/typecheck/production build 全部成功；Compose、镜像、non-root 和全栈健康检查全部成功。
- main 状态文档提交 `97ad829c6bbaac5946adf2444581c81352f3f4a0` 已记录集成范围、CI 与安全门禁；此文档更新后仍需确认最新 push CI。
- PR #7 身份认证设计文档已改写为“设计基线 + 当前实现状态”，并将 base 调整为 main；它是文档 PR，不是新增认证代码。最新 head 需要完整 PR CI 通过后再合并。
- PR #1 产品需求/架构文档仍为 draft，需检查内容是否与当前已实现功能、未实现 Runner 和课程映射状态一致，再决定是否转 ready。
- 后续优先级：
  1. 完成 PR #7 与 PR #1 的文档审校和合并。
  2. 更新本机教学试用手册，按当前 main 的实际启动流程、账号引导、课程/班级/学习档案功能核对步骤。
  3. 在用户 Windows/WSL/Docker 环境执行一次完整冒烟验收，并安排教师/学生真实课堂试用；不得用 GitHub CI 代替。
  4. 逐知识点建立经过核验的课程配套练习题集；不猜洛谷题号，检查题面来源、GNU++17 解法、样例、边界和难度梯度。
  5. 继续补齐提高级与 NOI 级课程正文，保持完整教学质量与 C++17 示例自检。
  6. 独立建设并验收生产 Runner 与沙箱监督器；在网络/文件系统隔离、资源限制、防重放、对抗测试和真实端到端验收前，学生代码执行保持关闭。
- 永久安全门禁：`ALLOW_PROBLEM_PUBLICATION=false`；API/普通 Worker 不执行学生代码；不执行破坏性卷删除；不暴露密钥或真实凭据。
