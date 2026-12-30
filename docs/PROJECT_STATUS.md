# HanboweiOJ 项目状态与推进日志

## 最新进展（2026-12-30）

- PR #158 已合并至 main，合并提交 `38e2e4162059ebb291e4af79062794ab554edab2`：修复撤销历史出勤后已过期课时包可能重新变为可用余额的问题；恢复原 allocation 后在同一事务中执行到期核销，并以流水与余额回归测试保护账务一致性。
- PR #159（依赖自动更新与 CodeQL）、#161（CI 缓存、Playwright 浏览器冒烟测试与开源组件评估）、#162（中国大陆网络可用性发布验收标准）、#163（生产环境 API 同源路由与反向代理部署说明）均已创建，当前均为开放、未合并状态；不得将开放 PR 视为已进入 main。
- PR #163 最新 HEAD `fad9987e6fe76b5130004e4c080d9d7d49702687` 的 CI run `52696043291` 已完成，backend、frontend、container-images 三个 Job 全部 success。覆盖后端风格/迁移/测试，前端依赖审计/类型检查/生产构建，以及 Compose 校验、隔离 worker profile、镜像 non-root 与全栈健康检查。
- PR #161 最新 HEAD `e21a04a47e612b0f8957592d830ea3da3b4ef78a` 最近已观察到三项 CI 全部通过；PR #159、#162 之前记录的 CI 通过结果仍需以各自最新 HEAD 为准，合并前不重复执行无意义审查。
- 生产 API 路由改造的部署约定：生产构建时显式设置空值 `NEXT_PUBLIC_API_BASE_URL=`，由同源反向代理将 `/api/` 转发至 API 服务并保留路径；公网 HTTPS、真实域名 CORS、Secure Cookie 与密钥管理必须按部署指南配置。
- 判题架构现状：API 只将学生提交写入持久化队列；Worker 使用独立数据库角色、租约/claim token、已审核测试包和 HTTPS/HMAC Runner 客户端对接隔离执行服务。Worker 本身不执行学生代码，也没有本地 subprocess 兜底。**生产隔离 Runner 服务、独立沙箱执行主机和资源限制对抗验收仍未交付，因此当前不能宣称学生 C++17 提交已可真实评测。**
- 学员课时管理已具备账户流水、课时包 allocation、排课/签到与撤销/到期处理等数据库迁移和业务基础；真实学校历史数据对账、并发与生产数据副本演练、请假/缺勤/补课政策确认仍是上线前事项。
- 中国大陆真实网络可达性尚未实测。海外 CI 不能证明大陆可访问；需要大陆网络环境验证登录、课程、提交、评测、比赛和静态资源全链路后，才能对外承诺可用。
- Windows/Docker Desktop 实机启动、管理员初始化、教师/学生测试账号冒烟、备份恢复演练仍需在学校实际机器完成；GitHub CI 不能替代现场验收。

> 本文件是项目进度的单一摘要入口。每批完成有意义的工作后更新本文件；已通过的检查记录一次，不重复消耗时间。

# HanboweiOJ 项目状态与推进日志

## 最新进展（2026-12-29）

- PR #157 已合并至 main（合并提交 `1ff3998a7a65737e3784934fcd24961ca4463985`）。学生课时余额读取新增 `available_balance_units` 与 `expired_pending_units`，保留原 `balance_units` 字段兼容旧客户端；GET 不写入核销流水。CI run `52485851674` 的 backend、frontend、container-images 全部 success。
- PR #158 正在处理一个账务边界：管理员撤销历史出勤时，若原课时包已经到期，必须在同一事务中先精确恢复原 allocation，再立即追加该包的 expiry ledger 与负 allocation，避免过期课时被重新显示为可用。回归测试覆盖 consumption → reversal → expiry、最终账户/包余额及分配归属。
- PR #158 最近一轮代码修正后 head 为 `5792f6b5e6aa199ba5104a8331359457a744eacb`；CI run `52487030098` 尚未开始执行 job，不能视为通过。此前一次 CI 只因 Ruff format 未通过，已按日志修正；后续必须以最新 HEAD 的 backend、frontend、container-images 全部成功为合并条件。
- 生产 C++17 Runner 与独立隔离执行环境仍未交付；学生提交仍不可真实编译执行。真实课时数据副本对账/迁移演练、Windows/Docker Desktop 实机验收和 Pages 手动启用也仍待完成。


> 本文件是项目进度的单一摘要入口。每完成一批有意义的代码或文档工作，先更新本文件，再更新交接记录；避免在多个文档重复写长篇进度。

## 当前状态（2026-12-19）

- 当前默认集成分支：`main`；本地教学试用应同步远端 `main`。最近一次代码集成提交（PR #58 merge）：`525c40cad671f0d8f261ce4b5956479ff04ce163`。
- PR #47 已合并（merge commit `1411729d30a683d15a08571bca4bcd442009b79b`）：为算术运算符课程增加洛谷 P5703「苹果采购」基础巩固题，并扩展全量课程映射完整性回归测试；CI run `50423721075` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #48 已合并（merge commit `64760d4367f11795dd0e55b03819c768e27656a3`）：为基本数据类型课程增加洛谷 P5704「字母转换」，补充 `std::toupper` 的安全用法、`int` 返回值与 `char` 输出转换说明；首次 CI 揭示旧课程目标数量断言过时，修正后 CI run `50424607001` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #49 已合并（merge commit `eed2960919071db4df4d3cbb5bd44fbf14d89d9f`）：为 `std::string` 课程增加 P5705「数字反转」，补充 `std::reverse`、左闭右开迭代器区间和固定格式字符串处理示例；增加运行时边界测试，覆盖小数点与零字符保留。修正格式门禁后 CI run `50425733049` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #51 已合并（merge commit `32b0c5af602829547ee31da8a88f3f0b36d16747`）：为分支结构课程增加 P5716「月份天数」，讲解完整公历闰年规则与月份分支；新增 C++17 运行时回归测试，覆盖 1900、2000、2019、2020 年及 2 月、4 月、1 月。CI run `50426222501` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #52 已合并（merge commit `7fe4eda4876e81f51f6ad38bb1e537afde987588`）：在分支结构课程中增加 P5711「闰年判断」基础巩固题，安排在 P5716 月份天数综合题之前；新增独立 C++17 例题和运行时测试，覆盖 1900、2000、2019、2020 与年份下界 1582。CI run `50426968029` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #53 已合并（merge commit `3b9659df5586ce20871b94b1cbf62dc6aa752029`）：分支结构课程增加 P5710「数的性质」，系统讲解逻辑与、逻辑或、布尔不等比较和双重否定；新增运行时测试覆盖四种真假组合。修正测试断言后 CI run `50427972681` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #54 已合并（merge commit `e590186d097b514bc6044779cdecd483401ea287`）：分支结构课程增加 P5712「Apples」，练习 0/1 单数与大于 1 复数的分支选择；新增精确输出回归测试，覆盖 0、1、2 和 100。修正课程数量断言后 CI run `50429114022` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #56 已合并（merge commit `9f6955882080862930f23fbda2a56a9dd0eb1c58`）：分支结构课程增加 P5713「洛谷团队系统」，讲解本地方案 `5*n` 与团队方案 `3*n+11` 的总耗时建模，区分一次性固定成本和变动成本；新增运行时测试覆盖 n=2、5、6、100。修正映射顺序断言后 CI run `50430045095` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #45 已合并（merge commit `d4c6394f99818fe9ee1117a7f28e7de20d1ce215`）：为入门级贪心课增加洛谷 P1803「凌乱的 yyy / 线段覆盖」迁移挑战；明确先按结束时间排序、再以 `start >= last_end` 选择区间，整体复杂度 O(n log n)。CI run `50423025043` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #43 已合并（merge commit `378e49924f07251f0623b8f372db1a0cf7dbdf94`）：为入门级二分查找课增加洛谷 P2249「查找」迁移挑战，明确其普及−难度高于基础必做；CI run `50274759420` 的 backend、frontend、container-images 三个 Job 全部 success。
- PR #44 已合并（merge commit `9137e81223ea6db324b7b2e499065f9eab4a6d34`）：为入门级排序课增加洛谷 P1059「明明的随机数」迁移挑战，覆盖小值域去重与升序输出；CI run `50279840002` 的 backend、frontend、container-images 三个 Job 全部 success。
- 贪心课 P1803 映射已随 PR #45 合并：洛谷官方题面核验了区间选择目标与 n≤10^6 约束；官方页未显示可确认的难度标签，因此“普及−”仅为本站教学分层，不冒称官方标记。CI 已复验通过。
- PR #27 已合并至 `main`（`a27c8a0d8f7fee3407bcc61d94bd4e21daafa84a`），集成账号/角色、NOI 课程、题库、班级作业、比赛、学习档案、判题队列和端到端教学试点测试。
- PR #30 已合并至 `main`（`e136a2456d514583211ecee57ec0cc6ed2bfdbb6`），`docs/PRODUCT_REQUIREMENTS.md` 第 8 节明确首版校内比赛、模拟赛、OI/ACM/自定义计分范围及验收要求。
- PR #31 已合并至 `main`（`7de0aff019da08ba32995053876cc96187e3fda8`），为比赛保存服务端分配的 `scoring_version`；新比赛与历史比赛初始版本均为 `1`，未知版本的排行榜请求在权限检查后 fail closed 返回 HTTP 409。
- main 合并后 CI run `50223558984` 三个 Job 全部 success：后端 `477 passed, 1 warning`，Ruff、PostgreSQL Alembic 迁移至 `0014_contest_scoring_version`、前端依赖审计/格式/类型/生产构建、Compose 默认与 Worker profile、non-root 镜像及全栈健康检查均通过。
- 题目内存配置限制为 16–4,096 MiB；迁移 `0013_problem_memory_limit_cap` 会将历史超限元数据收敛到上限。端到端教学试点测试覆盖题目审核/发布、班级、作业、提交入队、学生读取本人代码快照和教师进度隐私，但明确不执行学生代码。
- PR #32 已合并至 `main`（merge commit `2010c796a554b99c6853fd674103b539ca077e17`），新增可复用 ASGI Runner 请求提取/HMAC 认证适配器及 6 项回归测试；它不是生产 Runner 路由，也不执行代码。
- PR #32 的 push / pull_request CI run `50238790373`、`50238795975` 均成功，后端 `483 passed, 1 warning`；合并后 main CI run `50239212696` 也全部 success。该 PR 仅加入 ASGI/HMAC 认证适配器库代码，不是生产 Runner 路由。
- PR #33 已合并至 `main`（merge commit `24565937800b5d04607d3344b1b12a2b0e6f5f15`），为 2025 NOI 三阶段知识点目录增加覆盖回归：入门级 73、提高级 20、NOI 级 18；检查 ID 唯一性、阶段前缀、来源页码和难度系数范围。PR CI run `50240714473`、合并后 main CI run `50241045454` 全部 success，后端 `484 passed, 1 warning`，Ruff、Alembic 至 `0014_contest_scoring_version`、前端生产构建和容器健康检查通过。
- `main` 当前已核验并接入学生课程页的洛谷练习映射（18 项）：一维数组 P1046/P1427；循环结构 P5722/P5720/P5718；嵌套循环 P1428；基本数据类型 P5704；字符串 P5705；分支结构 P5712/P5713/P5710/P5711/P5716；运算符 P5703；排序 P5715/P1059；二分查找 P2249；贪心 P1803。PR #57 已合并，P5715 为排序课基础巩固，P1059 仍为迁移挑战。仍不代表全部入门课程已配齐；未核验题目不展示给学生。
- PR #57 已 squash 合并（merge commit `9546e5cbc45fb753edde90d843184570808a9530`）：排序课程新增 P5715「三位数排序」基础巩固题，配套三次比较交换的正确性说明，以及任意排列、重复值、0/100 边界的 C++17 编译运行回归测试。PR CI run `50430986807` 的 backend、frontend、container-images 三项全部 success。

- 原 PR #55 因分支冲突已关闭，由 PR #59 在最新 main 上重新提交 P5706 浮点格式化课程改进；新版本补充 `std::fixed`、`std::setprecision(3)` 的完整讲解，并新增 0 值、补零输出和整数输出的 C++17 运行时回归测试，等待 CI 全绿。




- 课程映射质量门禁已随 PR #47 合并：全量验证映射所引用课程已发布、洛谷题号全局唯一且格式正确、规范链接一致，并要求完整的审核元数据；未审核题目不会通过该门禁。
- 课程内容方面：自动化测试确认入门级已发布 74 节；三阶段知识点目录不等于三阶段课程正文已全部交付。提高级/NOI 级课程整合与洛谷练习题逐项核验分别跟踪在 issue #35、#34；除状态清单列出的已核验映射外，其他未核验课程的 `luogu_problems` 保持留空，不编造题号。
- `.env.example` 已显式设置 `ALLOW_PROBLEM_PUBLICATION=false`，Compose 默认值也保持关闭。
- 学生 C++17 代码仍只进入持久化判题队列，不会被编译或执行；生产 Runner、独立沙箱监督器和资源限制对抗验收仍未完成。
- 用户已授权助手自主决定常规 PR 合并；仍以最新 HEAD 的完整 CI、差异审查和安全门禁为前提。
- 本机状态：GitHub CI 已完成自动化验证，但尚未在用户 Windows 电脑执行本机冒烟测试。用户按《教学试用操作手册》启动后，仍需在实际机器核对环境、账号流程和持久化数据。

### 2026-12-18：Runner ASGI 请求体入口加固

- PR #36 已合并（`6750a478c82b2495aaec268293ffd5af15732fcc`）：ASGI 适配器在读取请求体前拒绝重复、格式错误或声明超限的 Content-Length；保留流式实际字节数上限，不能依赖声明长度作为唯一限制。
- PR #36 对应 CI run `50243078614` 的 backend、frontend、container-images 三个 Job 全部 success；未进行用户本机验证。
- PR #37 已合并（`782dc1962510731736445a0db40baadd1fb4f3cc`）：新增原始 ASGI 请求回归，覆盖缺失 Content-Length、低报 Content-Length、流式超限 fail closed，以及没有 Content-Length 的有界请求验签和解析。
- PR #37 对应 CI run `50245039337` 的 backend、frontend、container-images 三个 Job 全部 success。上述改动仍是可复用库与测试，不是生产 Runner 路由；反向代理/HTTP服务器预缓冲前的请求体限制、可信 Runner 身份、密钥运维和隔离执行环境仍未交付。

## 可试用范围

目前可用于受控的本机教学流程试用：

1. 管理员、教师、学生账号与角色权限。
2. 班级创建、学生加入和教师班级管理。
3. 已发布课程浏览、三个 NOI 级别筛选、个人课程完成进度。
4. 学习档案、班级课程完成汇总、错题归档与复习队列。
5. 已实现页面和 API 的集成演练；作业、比赛相关流程须先用测试账号完成课前逐项验收。

## 明确未交付 / 不得误用

- 学生 C++17 提交目前只进入持久化判题队列，**不会被真正编译或执行**。
- 仓库有 Runner 客户端、HMAC 请求签名和可复用的服务端验签/防重放原语；但这不等于已经部署生产 Runner HTTP 服务。
- 生产级隔离执行主机、服务端路由与凭据运维、独立沙箱监督器、资源限制对抗测试、独立计分复核、真实 C++17 端到端安全验收仍未完成。
- 保持 `ALLOW_PROBLEM_PUBLICATION=false`；不要为赶进度绕过题目发布门禁。
- 当前教学试用只限本机 localhost，不要直接暴露到局域网或公网。

## 最近验证记录

### 2026-12-18：课程列表序号语义修正

- 课程页按级别筛选后，卡片序号现在明确显示“入门级第 N 课 / 提高级第 N 课 / NOI 级第 N 课”，避免切换级别后把各级独立序号误解为整个课程体系的全局课次。
- 前端改动提交 `084c1bed`；等待最新 GitHub Actions 对该提交完成检查。


### 2026-12-18：建立单一项目状态入口

- 新增本文件，集中记录当前可试用范围、未交付边界、验证结果和下一阶段优先级；约定以后每批工作在此简要追加，避免多份文档重复长篇汇报。
- README 增加本页入口，并明确区分 HMAC 验签/防重放原语与尚未部署的生产 Runner 服务端。
- 状态页提交 `bc5b7940`、README 更新提交 `816bdf07`；对应文档 CI 需在 GitHub Actions 完成后确认。


### 2026-12-18：课程分级入口与教学试用手册

- 课程页从只请求入门级改为读取已发布课程与个人进度，支持入门级、提高级、NOI 级切换、各级课程数量和空状态提示。
- 新增《教学试用操作手册》，补齐 Windows 分支同步、环境配置、Compose 启动、数据库迁移、管理员初始化、账号创建、课前冒烟测试和课堂使用边界。
- CI run `50201195824`，功能提交 `184269f6`：frontend、backend、container-images 全部 success；后端 `460 passed, 1 warning`；Ruff、PostgreSQL 空库 Alembic 全量迁移、前端依赖审计/格式/类型/生产构建、容器 non-root 和 Compose 健康检查全部通过。
- 文档提交 `e1fd2269` 的 CI run `50201589047`：frontend、backend、container-images 全部 success。

### 2026-12-17：Runner 网关认证原语

- 增加 HMAC-SHA256 请求签名与验签、时间戳窗口、nonce 格式校验、Redis 原子防重放；Redis 不可用时 fail closed。
- 覆盖签名互操作、篡改请求、过期时间戳、重复 nonce、请求体上限和 replay-store 故障测试。
- 这只是安全构件，不是已上线的 Runner 服务；不可据此开放学生代码执行。

## 下一阶段优先级

按风险和教学价值排序，不以“页面数量”代替完成度：

1. **明日教学试用验收**：用户本机执行 runbook；记录真实启动、登录、教师建班、学生登录、课程进度、教师班级分析的结果与阻塞项。
2. **教学内容可用性**：检查已发布课程目录、知识点映射和课程正文；明确区分已发布、草稿、建设中，不制造虚假课程数量。
3. **题目与作业闭环**：确认题目发布审核、作业布置、学生提交记录、教师查看结果的权限和状态一致；在真实判题未完成前明确显示“暂不支持真实评测”。
4. **竞赛流程验收**：计分算法版本已持久化；仍需用测试账号覆盖创建、邀请、报名、赛中状态、计分和赛后查看。真实评测结果依赖 Runner，未交付前不得把排队记录误报为 AC/WA。
5. **Runner 安全交付**：先完成服务端与独立隔离架构、威胁模型、资源限制和对抗测试，再考虑启用真实 C++17 评测。不得将执行学生代码作为普通功能赶工上线。

## 后续进度记录规则

- 每批有意义的实现只追加一条简明记录：日期、功能、关键文件/API、测试结果、已知限制、下一步。
- 只在有新提交后检查一次对应 CI；CI 失败时再读取失败 Job 日志，避免反复轮询无变化的运行。
- 功能测试数和 CI 状态必须来自实际运行结果；没有本机验证时明确写“未验证”，不推测成功。
- 交接文档只保留决策、架构、安全边界和阶段摘要；详细时间线放在本文件。


### 2026-12-18：课程进度写操作补齐 CSRF 防护

- `PUT /api/v1/lessons/{lesson_id}/progress` 与 `DELETE /api/v1/lessons/{lesson_id}/progress` 现在统一调用浏览器请求 Origin + CSRF 校验，与账号、作业、错题等状态修改接口保持一致。
- 新增回归测试：拒绝 CSRF 校验失败的新增/删除请求，并确认数据库中的原有完成记录不被修改。
- 关键文件：`backend/app/lesson_routes.py`、`backend/tests/test_lesson_progress.py`。尚待最新 GitHub Actions 验证；未声称已完成本机测试。


### 2026-12-18：学习记录与错题本写操作统一 CSRF 防护

- 延伸安全审查发现，错题本新增、修改复习状态/备注/复习日期、删除记录三个浏览器写接口也缺少服务端 CSRF 校验；前端带令牌不能代替服务端验证。
- 已为课程进度 PUT/DELETE 及错题本 PUT/PATCH/DELETE 统一接入 Origin + double-submit CSRF 校验，并为两组接口增加拒绝校验失败请求、验证数据库记录不变的回归测试。
- 关键文件：`backend/app/lesson_routes.py`、`backend/app/learning_routes.py` 及对应测试。最新代码批次等待 GitHub Actions；尚未进行用户本机测试。


### 2026-12-18：课程详情页显示真实课程级别

- 修复课程详情页将所有课程固定标成“入门级”的展示问题；现在依据课程 ID 前缀分别显示“入门级 / 提高级 / NOI级”，并统一标注 C++17。
- 该修复与课程列表的分级筛选一致，避免学生进入提高级或 NOI 级课程后误判当前学习阶段。
- 关键文件：`frontend/app/lessons/[lessonId]/page.tsx`。等待本批 CI 验证。


### 2026-12-18：修正回归测试并统一自定义竞赛罚时

- 根据 CI run `50203875880` 日志修复错题本 CSRF 回归测试：将 API 返回的记录 ID 转回 UUID 后再交给 SQLAlchemy 查询；原失败点属于测试查询类型错误，接口的 403 拒绝断言均已通过。
- 竞赛计分复核发现 custom 模式计算总榜罚时一直使用默认 20 分钟，忽略竞赛创建时配置的 `penalty_minutes`；现将配置传入自定义计分函数，并对负数、布尔值和非整数配置做一致校验。
- 新增 custom 罚时配置测试，覆盖自定义 5 分钟罚时及非法参数。
- 关键文件：`backend/tests/test_learning_routes.py`、`backend/app/contest_scoring.py`、`backend/app/contest_routes.py`、`backend/tests/test_contest_scoring.py`。复查时补齐该测试文件的 `UUID` 导入，避免测试运行阶段出现名称未定义。
- CI run `50206679053` 首轮结果：前端通过；后端在 Ruff import-sort 阶段失败，原因是新增 `UUID` 导入顺序不符合规范，尚未运行后端测试；容器镜像仍在执行。已按 Ruff 要求调整导入顺序，修复提交 `8b501a0d`，等待下一轮完整 CI。
- 以上修改已推送到 `feat/mvp-integration`；未声称本机测试通过。


### 2026-12-18：课程详情级别改为读取课程元数据

- 复核课程目录发现，课程列表和后端课程详情都提供明确的 `stage` 字段；仅从课程 ID 前缀推断级别并不可靠，可能在未来课程 ID 命名调整时显示错误。
- 课程详情页现在直接读取 API 返回的 `stage`（beginner / intermediate / noi）显示级别，与课程列表的数据源保持一致。
- 关键文件：`frontend/app/lessons/[lessonId]/page.tsx`。等待新 CI 验证。


### 2026-12-18：自定义竞赛罚时端到端计分回归测试

- 在竞赛 API 层新增 custom 模式排行榜测试：构造一次错误提交和一次通过提交，验证比赛配置的 5 分钟罚时被正确应用到总榜与单题罚时。
- 与计分函数单元测试配合，覆盖配置传递、罚时计算和排行榜响应。
- 关键文件：`backend/tests/test_contest_routes.py`。
- 最近一次后端 CI 曾在 Ruff 导入排序阶段失败，已修复导入顺序；随后 CI 因紧接着推送新提交而取消，未运行完整后端测试。本次批次等待新 CI 完成。


### 2026-12-18：提交详情避免误显示零分

- 提交仍处于 queued / compiling / judging 时，详情页不再显示数据库初始分数 `0 分`，改为明确显示“待评测”，避免学生把尚未运行的提交误认为零分结果。
- 关键文件：`frontend/app/submissions/[submissionId]/page.tsx`。
- CI run `50207096358`：前端依赖审计、格式、类型检查和生产构建通过；后端在安装阶段因后续新提交而取消，尚未执行 Ruff、后端测试与迁移验证；容器镜像构建仍在进行。当前代码批次将以最新提交触发新的完整 CI。


### 2026-12-18：修正 custom 排行榜单题得分与罚时展示

- 深入复核排行榜响应发现，custom 模式总榜已按 OI 最优得分计算，但单题明细却沿用了 ACM 全有或全无得分规则，导致部分分在总榜和单题明细不一致。
- 现将 custom 模式单题得分改为与 OI 一致的最高有效得分，同时保留按配置罚时计算；ACM 模式仍按是否通过计算单题分。
- 单题罚时统一转为整数秒，避免提交时间含微秒时把浮点数传入整数响应字段而触发响应校验错误；OI 模式单题罚时明确初始化为 0。
- 新增 API 回归测试：覆盖 custom 模式部分分、错误提交后通过、5 分钟自定义罚时及含微秒时间戳的提交。
- 关键文件：`backend/app/contest_routes.py`、`backend/tests/test_contest_routes.py`。
- CI run `50207241085` 前端依赖审计、格式、类型检查和生产构建通过；后端在 Ruff 格式检查阶段失败，原因是新测试函数前多出一行空行，已修复。后端测试尚未执行，当前批次等待新 CI。

### 2026-12-18：修复错题本 CSRF 回归测试的 UUID 查询类型

- 最新代码提交 `b2e1bd1c` 的 CI run `50207558668`：frontend 与 container-images 通过；backend Ruff 通过，但测试为 `466 passed, 1 failed`，迁移检查因测试失败未执行。
- 失败点仍是 SQLite 测试中把 API 返回的字符串 UUID 直接传给 SQLAlchemy UUID 主键查询；这次出现在 `test_mistake_archive_mutations_reject_failed_csrf` 的数据库状态复核步骤。CSRF 拒绝断言已通过，失败发生在验证记录未改变的查询类型转换。
- 已在 `backend/tests/test_learning_routes.py` 将该查询改为 `UUID(mistake_id)`，提交 `f53911bb`。这是测试代码修正，不改变接口行为；等待新 CI 完整验证。
- 未进行用户本机测试；PR #24 继续保持 open/draft，不合并；题目发布门禁与学生代码执行安全边界保持不变。


### 2026-12-18：私有比赛退赛访问权限回归测试

- 对照比赛列表与排行榜访问逻辑，补齐私有比赛参赛者退赛后的权限回归测试：退赛学生不应继续在自己的比赛列表中看到该私有比赛，也不应继续访问排行榜；比赛创建教师仍可正常查看。
- 测试直接构造 withdrawn 参赛状态，分别验证学生列表过滤、排行榜 404 和比赛所有者访问，避免仅覆盖“取消资格”而遗漏“主动退赛”状态。
- 关键文件：`backend/tests/test_contest_routes.py`；测试提交 `9f9ca56d`。待本批 GitHub Actions 完整验证。
- 上一批提交 `9fe42f0a` 的 CI run `50208663531` 已全部通过：后端 `467 passed, 1 warning`，Ruff 通过，PostgreSQL 全量迁移通过；前端检查/构建、容器 non-root 与 Compose 健康检查通过。
- 未进行用户本机测试；PR #24 保持 open/draft，不合并；题目发布门禁与学生代码执行安全边界不变。

### 2026-12-18：比赛退赛后的提交权限回归覆盖

- 扩展 `backend/tests/test_submission_routes.py` 中比赛提交测试：参赛者状态为 `withdrawn` 时，提交 API 必须返回 404 且不得创建 Submission；恢复为 `registered` 后，正常提交仍返回 202。
- 与私有比赛列表/排行榜的退赛访问测试形成互补，覆盖“查看比赛”和“继续提交”两条独立权限路径。
- 测试提交：`9819d972`。该提交的 CI 尚未取得可验证运行结果，不将其视为已通过。
- PR #24 继续保持 open/draft；题目发布门禁保持关闭；学生代码仍不得在 API/worker 本机执行。

### 2026-12-18：作业提交资格边界回归覆盖

- 扩展作业提交权限测试：学生必须属于 active 班级成员且班级本身 active；成员离班（`left`）或班级归档（`archived`）后，继续提交均返回 404。
- 与原有“无成员资格拒绝 / 有效成员允许”场景合并在同一回归测试中，避免只验证缺少成员记录而遗漏状态变更。
- 测试提交：`37103970`；当前分支最新提交还需 CI/本地测试验证，不能据此宣称测试通过。

### 2026-12-18：密码修改后的浏览器会话清理回归断言

- 扩展密码修改成功测试，除验证密码哈希更新、所有会话撤销和要求重新认证外，进一步断言响应确实下发了匹配会话 Cookie 的删除指令（Max-Age=0）。
- 该断言覆盖浏览器端凭据清理，避免仅验证服务端撤销数据库记录而遗漏客户端 Cookie 清除。
- 测试提交：`e5ade956`。尚未取得此提交对应的 CI 结果，不标记为验证通过。

### 2026-12-18：修复判题测试包并发写入的原子发布窗口

- 复核 POSIX 内容寻址存储时发现，原实现通过 hard link 发布临时文件，再 unlink 临时名；在两步之间，正式文件的链接数短暂为 2，而读取端要求链接数必须为 1，可能导致并发上传/判题读取出现瞬时失败。
- 改为在同一目录内使用原子 `os.replace` 发布已完成 SHA-256 校验的临时文件。并发写入同一 digest 时，各写入者只能发布相同内容；读取端不再遇到临时双链接窗口。
- 新增并发回归测试：8 个并发线程执行 32 次同内容写入，验证返回唯一规范 key、最终对象可完整读取且链接数为 1。
- 关键文件：`backend/app/test_package_storage.py`、`backend/tests/test_test_package_storage.py`；代码提交 `57a60282`，测试提交 `62308562`。等待 CI 验证。

- 补充密码修改失败路径测试：当前密码错误时必须返回 401，不能更新密码哈希、撤销任何现有会话或清除当前会话 Cookie。测试提交：`7022f9c8`；与成功路径的 Cookie 清理断言共同覆盖密码修改的成功/失败两侧。

### 2026-12-18：Runner 签名请求强制禁止 HTTP 重定向

- 审查 HTTP Runner 客户端发现：默认创建的 httpx.Client 禁止重定向，但调用方可以注入自定义 Client；若该 Client 开启重定向，签名请求中的学生源代码、测试包和自定义 HMAC 头可能被转发到重定向目标。
- 在每次 `client.stream` 请求上显式设置 `follow_redirects=False`，不再依赖客户端实例的默认配置。
- 新增回归测试：即使注入的 Client 配置为允许重定向，Runner 返回 307 时也不得向外部目标发出第二个请求。
- 关键文件：`backend/app/runner_client.py`、`backend/tests/test_runner_client.py`；代码提交 `dfb636e5`，测试提交 `6ab23199`。等待 CI 验证。

- 进一步加固 Runner 目标地址：即使注入的 `httpx.Client` 配置了不同的 `base_url`，每次请求也使用初始化时已验证的 HTTPS origin 生成绝对 URL，避免相对路径请求被发送到客户端自身的其他主机。新增错误 `base_url` 注入回归测试。代码提交 `d38de103`，测试提交 `5fd79269`；与禁用重定向的保护共同约束签名请求目的地，等待 CI 验证。

- CI 对提交 `3df8fd4f` 的后端任务已定位到唯一失败：`test_test_package_storage.py` 的标准库 import 顺序未通过 Ruff（I001），并非测试逻辑失败。已按 Ruff 要求调整 import 顺序，修复提交 `8da0aeb8`。该 CI 运行的前端任务通过；容器任务当时仍在运行。修复后的最新提交需要新的 CI 结果确认。

- 第二轮 CI 已确认 Python Ruff lint 全部通过，但 `ruff format --check` 指出三个新增测试文件在函数间少了一个空行（格式问题，不是逻辑错误）；已按 Ruff 格式规范修正 `test_auth_routes.py`、`test_runner_client.py`、`test_test_package_storage.py`。修复提交分别为 `deaa3ef7`、`06bc036a`、`15953c2e`。等待最新 CI 重新确认格式、测试和迁移。
- 同时将密码修改失败测试的长函数签名按 Ruff 自动格式拆行；提交：`f3c07f52`。

- 在保留原子替换的同时，恢复重复写入时对已存在对象的完整性检查：如果 digest 路径已存在但内容与其 SHA-256 不符，拒绝覆盖并报完整性错误；这样既避免硬链接双链接窗口，也不掩盖已存在对象遭篡改的事实。新增回归测试验证重复 `put` 会拒绝篡改对象，后续 `get` 仍拒绝该对象。代码提交 `7725cfcd`，测试提交 `b9f47a72`、`c441d707`；等待 CI。


### 2026-12-18：修复密码修改回归测试的 Ruff 格式问题

- 最新提交 `a89bb58e` 对应 CI run `50211253647`：前端与容器镜像任务通过；后端在 `ruff check` 通过后，`ruff format --check` 指出 `backend/tests/test_auth_routes.py` 中一个新增测试函数签名未按 Ruff 规范格式化，因此后端测试与迁移检查被跳过。
- 已按 CI 给出的唯一格式差异修正函数签名，提交 `3b1f477e`。该修改仅调整测试代码格式，不改变测试逻辑或应用行为。
- 新提交 CI run `50212736703` 已触发，当前后端与容器任务执行中、前端任务排队；尚未将本批标记为通过。合并决策以最新 HEAD 的完整 CI、代码审查及安全门禁为依据。


### 2026-12-18：修复内容寻址存储并发发布的 inode 生命周期竞态

- 最新 CI run `50212793391`：前端和容器镜像任务通过；后端 Ruff 检查通过，测试结果为 472 passed、1 failed。唯一失败是新增的并发写入测试：一个写入者在另一个写入者原子替换正式文件时读取旧 inode，旧 inode 的链接数已变为 0，因此被完整性检查正确拒绝。
- 根因不是内容摘要错误，而是并发发布者仍会对已存在的有效对象执行替换。修正为对 digest 目录文件描述符使用 POSIX `flock(LOCK_EX)` 串行化发布；锁内若已存在对象且摘要正确，直接复用，不再替换；若对象损坏则拒绝；仅在对象不存在时原子发布临时文件。
- 该策略保留了“不可变对象”语义，避免有效对象 inode 在读取期间被替换，也避免并发写入时短暂出现链接数异常。临时文件仍在同目录创建、完整写入并 fsync 后才发布。
- 修复提交：`0e98c7a3`。当前提交尚待 CI 重新验证；不得将本次修复标记为已通过。


- 修复后的完整验证：CI run `50215379966`（HEAD `7bb23f6233c74d5a7a30d25560eaa9f91ca86785`）全部任务 success。后端 `473 passed, 1 warning`，Ruff 与 PostgreSQL 空库 Alembic 全量迁移通过；前端依赖审计、格式/类型检查和生产构建通过；容器 Compose 配置、可选 Worker profile、API/Web non-root 镜像检查和全栈健康检查通过。该结果覆盖目录锁串行化与不可变对象复用修复。


### 2026-12-18：串行化题目测试包审核与发布状态转换

- 安全复核发现上传测试包、独立审核、提交审核和发布流程存在并发状态竞态：请求可能基于旧的题目/版本状态继续写入，导致包在版本已发布后仍被附加或审核状态在发布后被更改。
- 统一按 problem → problem version → test package 的顺序获取行锁；上传在完成 ZIP 校验和私有存储后重新锁定并复核版本状态与现存包；审核、送审和发布均在锁内重新读取状态及包审核结果，避免互相穿越。
- 关键文件：`backend/app/problem_routes.py`。修复提交 `ae503202`；CI run `50216153899` 全部 success，后端 `473 passed, 1 warning`，Ruff、迁移、前端和容器健康检查均通过。


### 2026-12-18：比赛时间边界与状态转换并发加固

- 提交记录现在使用与作业/比赛准入校验相同的服务端接收时间，避免请求在截止前被接受、但数据库默认时间因提交延迟落到截止之后而被排行榜排除。
- 比赛题目编排与比赛排期统一锁定比赛记录；公开报名、单人邀请和班级批量邀请也锁定比赛记录，避免与排期/开赛状态转换交错。所有新增或重新报名的参赛记录都保存同一接收时间。
- 新增回归测试覆盖比赛开始时刻的半开边界：恰好在 starts_at 报名必须拒绝；开始前一微秒接受，并保存准确的服务端接收时间。
- 关键文件：`backend/app/submission_routes.py`、`backend/app/contest_routes.py`、对应测试。CI run `50217365323` 全部 success，后端 `474 passed, 1 warning`。


### 2026-12-18：合并后分支与交接信息复核

- PR #24 已合并，合并提交 `a294794c674983efbf939d6c6a363c43416f2d45` 的 CI run `50216854507` 全绿。
- 后续分支 `feat/mvp-post-merge-hardening` 的功能代码提交 `95f6b161` 通过 CI run `50217365323`（474 passed, 1 warning）；交接记录、项目状态和教学试用手册更新后的 HEAD `3d53957a` 通过 CI run `50217700505` 全绿。
- 仍未在用户 Windows 设备执行本机冒烟或实际课堂验收；当前自动化 CI 不等于用户本机已部署。


### 2026-12-18：最终交接信息与自动化验证同步

- 项目状态页和交接记录已纠正 Runner 能力描述：仓库已有可复用 HMAC 验签与 Redis nonce claim 原语，但尚未集成到生产 Runner HTTP gateway，也没有部署独立隔离执行环境。
- 当前文档 HEAD `d3563f892949bbf7a410b19ee0bfe76a1fdfc042` 对应 CI run `50218029471` 全部 success；后端 `474 passed, 1 warning`，前端、Ruff、迁移、镜像 non-root 与 Compose 全栈健康检查均通过。


### 2026-12-18：作业开放与截止时刻边界测试修正

- PR #26 已合并至 `feat/first-curriculum-lesson`，合并提交 `e227cf41df6e7871761292f3424df9e8246ddc8f`。
- 修正边界测试的数据构造：数据库约束要求 `due_at > available_at`，因此分别使用两个合法时间窗口验证 `available_at` 与 `due_at` 的等时刻提交；两次提交均断言保存服务端接收时间。
- 分支 HEAD `528e31e872abdba7c8d0e352e2adc9f2c4231ec2` 的 CI run `50218972282` 全部成功。合并提交后的目标分支 CI 尚待 GitHub Actions 触发/确认。
- 本次仅调整测试覆盖，不改变作业业务规则；真实 C++17 Runner 与学生代码执行发布门禁保持关闭。


### 2026-12-18：校正作业列表 API 文档的开放时间口径

- 对照 `classroom_routes.py` 的学生查询条件复核 API 文档，发现旧文档误称学生可提前看到未来作业；实际实现是学生仅看到开放时间已到或未设置开放时间的作业，教师可预览自己班级的预定作业。
- 已修正 `docs/API_MVP.md` 的接口表和说明，使文档与服务端权限/可见性行为一致；未改变业务代码。

- 补充校正 `/classrooms` 角色可见性说明：管理员可见全部班级，教师可见自己管理的班级，学生仅见自己仍在班且班级 active 的班级；对应说明已同步到 `docs/API_MVP.md`。


### 2026-12-18：MVP 集成至 main 与端到端教学流程验收

- PR #27 已合并到默认分支 `main`（merge commit `a27c8a0d8f7fee3407bcc61d94bd4e21daafa84a`），集成账号/角色、NOI 课程、题库、班级作业、比赛、学习档案、判题队列和安全文档。
- 端到端教学试点测试覆盖：题目草稿创建、测试包上传与独立审核、管理员发布、教师建班/加学生/布置作业、学生可见作业并提交、持久化队列回执、学生读取自己的代码快照、教师查看不含源码的进度报告。测试明确停在队列，不执行 C++。
- 题目内存限制从原先过宽的上限收紧为 16–4,096 MiB；新增数据库约束和迁移 `0013_problem_memory_limit_cap`，旧数据超限值在迁移时收敛到 4,096 MiB。
- 源代码 HEAD `9d8c39b3ab8efa67c4bcd275009624d694b752fa` 的 PR CI run `50220977463` 全部 success（后端 476 passed, 1 warning）；main 合并后的 CI run `50221510360` 也全部 success。
- README 与教学试用手册已同步为以 `main` 为本地试用分支，并校正 HMAC 原语已实现、生产 Runner HTTP 服务尚未部署的描述。Windows 本机试用仍待用户实际执行；生产 Runner 与真实代码执行继续保持关闭。


### 2026-12-18：比赛范围与计分算法版本化

- PR #30 将比赛系统正式纳入首版产品需求：校内训练赛、周期赛、CSP-J/CSP-S 模拟赛、NOI 专项训练与选拔赛；全国级大型赛事运营和超高并发保障不纳入首版。
- PR #31 新增比赛 `scoring_version` 字段及迁移 `0014_contest_scoring_version`。版本由服务端创建时分配，API 返回并在比赛详情页展示；未知版本不能被新算法静默重算，排行榜请求返回 409。
- PR #31 CI run `50223184599` 和 main 合并后 CI run `50223558984` 均通过；后端 477 passed、1 warning，迁移至 0014 成功。
- 未来调整计分语义时，必须保留仍被历史比赛引用的旧版本实现，并增加版本专属分发与回归测试；不得原地替换旧算法。


### 2026-12-18：统一交接、路线图与本机试用文档的当前基线

- 发现交接记录和路线图仍保留 PR #24 open/draft、旧分支为当前分支等历史状态，容易让后续开发误判；现增加置顶权威状态快照，明确 main、PR #27/#30/#31 的合并结果、最新 CI 与当前安全门槛，历史日志仅作追溯。
- 教学试用手册已更新至 PR #31 合并后的代码基线，明确 CI run `50223558984`（代码集成）和 `50223897556`（当前文档 HEAD）均成功。
- 当前代码集成提交 `7de0aff019da08ba32995053876cc96187e3fda8`；文档 HEAD `07d307facd1bc6141c632a41d230207f2dae65fd`；run `50223897556` 的 frontend、backend、container-images 全部 success。
- 这些文档修正不改变运行时代码，也不改变安全门禁：`ALLOW_PROBLEM_PUBLICATION=false`，学生代码只排队、不执行；生产 Runner 与独立沙箱尚未交付；Windows 本机与真实课堂验收仍待实际完成。


### 2026-12-18：合并 ASGI Runner 请求认证适配器（非生产网关）

- PR #32 已合并至 `main`，merge commit `2010c796a554b99c6853fd674103b539ca077e17`。
- 新增 `backend/app/runner_gateway_http.py`：提取 ASGI 原始 path/query 与原始 body，拒绝重复认证头，限制流式请求体大小，并在线程池执行同步 HMAC/Redis nonce 验证；新增 6 项回归测试。
- PR push CI run `50238790373` 与 pull_request CI run `50238795975` 均全部 success：后端 `483 passed, 1 warning`，Ruff、Alembic 至 `0014_contest_scoring_version`、前端审计/格式/类型/构建、容器 non-root 和 Compose 健康检查通过。
- 该适配器仅为未来网关复用的库代码，没有生产 HTTP 路由、可信传输身份提供器、密钥轮换流程、沙箱监督器或隔离执行主机；不能据此开放学生代码执行。合并后 CI run `50239129772` 仍需完成。


### 2026-12-18：补齐三阶段 NOI 知识点目录回归基线

- PR #33 已合并至 `main`（merge commit `24565937800b5d04607d3344b1b12a2b0e6f5f15`）。
- 新测试将当前 2025 NOI 知识点目录基线固定为入门级 73、提高级 20、NOI 级 18；校验三阶段均非空、ID 全局唯一、阶段前缀正确，来源页码和难度系数处于各阶段声明范围。
- PR CI run `50240714473` 和合并后 CI run `50241045454` 均通过；合并后后端 `484 passed, 1 warning`，Ruff、Alembic、前端生产构建、non-root 镜像和 Compose 健康检查通过。
- 另创建 issue #34 跟踪洛谷练习题的逐项核验和课程映射，issue #35 跟踪提高级/NOI 级课程内容整合并保留原课程编号。课程目录数据与已发布课程正文、练习题映射分别验收，不混为一谈。


### 2026-12-18：首批洛谷配套练习映射合并

- PR #38 已 squash 合并至 `main`，合并提交 `089f1a256d3dd5221b4a4ea9e61878bf6bb50204`。
- 为入门级数组课程关联经核验的洛谷 P1046，为嵌套循环课程关联经核验的 P1428；课程详情只展示 `verification_status=verified` 的映射，并呈现教学层级、难度依据、推荐理由和学习目标。
- 后端新增映射关联、元数据完整性、题目 ID 唯一性、未知课程引用和未审核映射不向学生展示等回归测试；前端增加洛谷练习展示区域。
- PR head `6da71d8fbda838d204ea19e77b29b254a7f1e971` 的 CI run `50245563208` 中 frontend、backend、container-images 三项全部 success。
- 当前仅完成首批两个逐项核验映射，不代表 74 节入门课程或提高级/NOI 级课程已全部配齐。后续继续按 issue #34 逐题审核，保持未核验题目不对学生展示；提高级/NOI 级正文整合继续按 issue #35 跟踪。

### 2026-12-18：第二项数组课程洛谷练习映射合并

- PR #39 已 squash 合并至 `main`，合并提交 `ef39db84328e826ebe8e984c31dbf44d97058506`。
- 为入门级一维数组课程新增经官方题面核验的洛谷 P1427「小鱼的数字游戏」；核验输入结束标记、逆序输出要求及最多 100 个整数的约束。官方页未提供可确认的难度标记，因此难度明确标为本站教学分层判断。
- 数组课程现有 P1046、P1427 两项映射；后端测试覆盖映射 ID 顺序、课程引用与元数据，并继续仅向学生展示已核验映射。
- 修复 Ruff 格式检查后，CI run `50246320118` 的 backend、frontend、container-images 三项全部 success；PR 以该最新 HEAD 合并。未进行用户 Windows 本机验证。
- 下一步继续逐项审查课程正文与洛谷题目约束，尤其避免将超出当前算法复杂度或知识范围的题目提前绑定；生产 Runner 与真实 C++17 执行安全门禁保持不变。

### 2026-12-18：循环课程洛谷练习映射合并

- PR #40 已 squash 合并至 `main`，合并提交 `df916c89f8c0659ce8da92380d7889b51ecd0035`。
- 为入门级循环课程新增经核验的洛谷 P5722「〖深基4.例11〗数列求和」；官方题面明确要求逐项求和、禁止直接套用等差数列求和公式，数据范围为 1≤n≤100；官方题目列表标注难度为“入门”。
- 推荐理由与课程中的 for 循环、累加器初始化、循环边界和逐项累加练习直接对应；回归测试现覆盖数组、循环和嵌套循环三类课程映射。
- PR HEAD `ca21f3b3ab367e0742c0c457cc59e3f95e72b790` 对应 CI run `50246775238` 的 backend、frontend、container-images 三项全部 success；后端 Ruff、完整测试和 PostgreSQL Alembic 迁移均通过，前端生产构建及容器 non-root/健康检查通过。
- 本批只新增一项逐题核验映射；未进行用户 Windows 本机验证。下一步继续审核后续课程题目匹配，不以数量替代质量。

### 2026-12-18：循环课程补充 while 循环练习映射

- PR #41 已 squash 合并至 `main`，合并提交 `80eb6087822a1f1944aac2503227ea2d229b4369`。
- 为入门级循环课程新增经官方题面核验的洛谷 P5720「〖深基4.例4〗一尺之棰」，覆盖 while 循环条件控制、每轮状态更新、整数除以 2 向下取整和计数器；教学说明特别标注 a=1 的边界与初始天数计数，避免差一天。
- 官方题目页核验题号、标题、操作规则、输入输出和 1≤a≤10^9；官方英文题目页核验难度 Beginner。回归测试将循环课映射固定为 P5722（for 累加）与 P5720（while 条件循环）。
- PR HEAD `81c2477fef8b3804150520379eeac249621cc27e` 对应 CI run `50247258941` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、Alembic 迁移、前端生产构建和容器健康检查通过。
- 本批只新增一项逐题核验映射；未进行用户 Windows 本机验证。后续继续逐项核验，题目与课程知识范围不匹配时宁可不收录。


### 2026-12-18：循环课程补充单次遍历求最小值练习

- 新增洛谷 P5718「〖深基4.例2〗找最小值」候选映射并按官方题面核验：读入 n 个非负整数，输出最小值；约束为 n≤100、0≤a_i≤1000，官方英文题目页标注 Beginner。
- 课程匹配采用流式单次遍历：首个输入值初始化当前最小值，后续每个值通过条件判断更新；不要求数组、排序或 STL，符合循环课已讲授的计数循环、条件判断和状态更新。教学目标特别防止把最小值错误初始化为 0，并覆盖 n=1 边界。
- 变更仅扩展循环课已核验映射和回归断言；等待 PR CI 全部通过后再合并。官方来源：洛谷 P5718 https://www.luogu.com.cn/problem/P5718。
- 未进行用户 Windows 本机测试；学生代码仍只入队、不执行，生产 Runner 安全门禁不变。


### 2026-12-18：P5718 循环练习映射合并

- PR #42 已 squash 合并至 `main`，merge commit `ad8c1014f0616e51bc9e5f1979d8fea2e6a9390d`。
- 入门级循环课新增经官方题面核验的洛谷 P5718「〖深基4.例2〗找最小值」；采用首个输入值初始化最小值、后续单次遍历更新的解法，符合循环课已覆盖的计数循环、条件判断和状态维护，不要求提前学习数组或排序。
- PR HEAD `5644bdebccc0ba35df166567c8fab2fae307788e` 的 push CI run `50264008228` 与 pull_request CI run `50264029099` 的 backend、frontend、container-images 三项全部 success；Ruff、后端测试、PostgreSQL 迁移、前端生产构建、容器 non-root 与 Compose 健康检查通过。
- 本批仍未进行用户 Windows 本机或真实课堂验证；学生 C++17 代码仍只入队、不执行，生产 Runner 与独立沙箱安全门禁不变。

### 2026-12-18：二分查找课程补充洛谷迁移挑战

- 为入门级二分查找课程关联洛谷 P2249「〖深基13.例1〗查找」，作为迁移挑战而非基础必做题；官方题目页标注难度为普及−。
- 已核验官方题面：序列单调不减、对多次查询返回目标值第一次出现的 1-based 编号，未找到输出 -1；数据范围 n≤10^6、m≤10^5、元素与查询值不超过 10^9。
- 推荐说明明确提示重复元素的首次位置、0-based 下标转 1-based 编号、未命中边界和快速输入输出；不复制题面、样例或题解。
- 更新集中映射表、课程教师备注和自动化回归测试；测试锁定 P2249、课程引用、迁移挑战层级、官方难度字段及通用核验元数据。
- 官方来源：https://www.luogu.com.cn/problem/P2249
- 本批代码尚未取得 CI 结果；未进行本机测试，未标记为通过。学生代码仍不执行，题目发布门禁保持关闭。

- 后续验证结果：PR #43 HEAD `a55b3da6c2e04a9506216b422b08348e48cc8b02` 的 CI run `50274759420` 已完成，backend、frontend、container-images 三个 job 全部 success；PR #43 已在该 HEAD 未变化的前提下转为 Ready 并 squash 合并。
- 合并提交：`378e49924f07251f0623b8f372db1a0cf7dbdf94`。本次 CI 覆盖后端 Ruff/pytest/PostgreSQL 迁移、前端依赖审计/格式类型检查/生产构建，以及容器镜像 non-root 和 Compose 健康检查。
- CI 成功仅证明本次自动化流水线通过，不代表用户 Windows 环境或真实课堂验收完成；生产 Runner、安全沙箱和题目发布门禁仍按既定要求保持关闭。

### 2026-12-18：基础排序课程补充洛谷 P1059 迁移挑战

- 为基础排序课程关联洛谷 P1059「[NOIP 2006 普及组] 明明的随机数」，定位为迁移挑战而非必做入门题；洛谷官方题目页标注难度为普及−。
- 官方题面核验：输入 N 个 1 到 1000 的整数（N≤100），删除重复值并按升序输出不同数字的数量与序列。
- 课程匹配重点为小值域计数/标记数组、去重、按值域顺序输出及边界检查；不要求把 STL set 当作已学前置知识。
- 已更新集中题目映射、课程教师备注和回归测试，测试检查题目与课程关联、迁移挑战定位、难度和通用核验字段。
- 官方来源：https://www.luogu.com.cn/problem/P1059
- 本批代码尚未取得 CI 结果；未进行本机测试，不能标记为通过。学生代码执行与题目发布安全门禁保持关闭。


### 2026-12-19：洛谷映射完整性测试支持三阶段课程

- 将全量映射引用测试中的阶段断言由仅允许 beginner 改为允许 beginner、intermediate、noi；仍要求映射课程存在且已发布，题号全局唯一，题号/链接格式正确，且每项审核元数据完整。
- 当前实际映射仍以入门级课程为主；本测试变更只是为提高级与 NOI 级课程发布后的映射验证预留正确门禁，不代表高阶段课程或题目映射已完成。
- 等待 CI 全部通过后再合并。

### 2026-12-19：三阶段洛谷映射完整性门禁合并

- PR #58 已 squash 合并，提交 `525c40cad671f0d8f261ce4b5956479ff04ce163`。
- 全量映射测试不再硬编码阶段枚举，而是从 `curriculum_catalog.STAGES` 动态读取合法阶段 ID；继续校验课程已发布、题号全局唯一、洛谷链接与题号一致、审核状态及元数据完整。
- PR #58 CI run `50439165642` 的 backend、frontend、container-images 三项全部 success。
- 当前映射表共 18 项，18 个题号均唯一且标记 verified；覆盖多个入门级课程专题。此数量仅代表已核验映射记录，不代表 74 节入门课程全部配齐，更不代表提高级/NOI 级映射完成。
- P5706 浮点格式化课程由 PR #59 跟进；此前 CI 失败原因是 Ruff 格式检查，已按日志修正为 Ruff 期望格式，最新 HEAD `65162afe57d45d9074ce7e00aba3dfd4b79908f6` 正在重新运行 CI，尚未合并。
- 学生提交代码仍只进入持久化判题队列，不执行；生产 Runner、独立沙箱及资源限制对抗验收未完成，题目发布门禁继续关闭。

### 2026-12-19：基本数据类型课程补充固定精度输出练习

- PR #59 已 squash 合并至 `main`，合并提交 `0a839241a24701f569ee5d97ec4540eeacacbcb2`。
- 基本数据类型课程新增浮点除法与固定三位小数输出内容，解释 `std::fixed` 与 `std::setprecision(3)` 的配合关系、整数输出不受浮点格式影响及常见精度误区。
- 关联经官方题面核验的洛谷 P5706「再分一遍」，作为格式化输出基础练习；增加课堂练习、独立练习、易错点和掌握检查。
- PR HEAD `43d4c6edfb0feb674e09dcd986af688bfc8e61fe` 的 push CI run `50440171019` 与 pull_request CI run `50440175651` 的 backend、frontend、container-images 三项全部 success。
- P5706 是基本数据类型课程新增的一项练习，不代表所有浮点数格式化专题均已覆盖；用户 Windows 本机与真实课堂验证尚未进行。

### 2026-12-19：提高级 STL 迭代器课程首节进入 CI 验收

- PR #60 新增 `intermediate.cpp.stl_iterators.lesson-01`，对应 CCF-NOI-2025 第 19 页、难度系数 5；包含迭代器区间、只读迭代器、算法迭代器要求、vector 迭代器失效、7 个完整示例和分层练习。
- 新增测试检查课程阶段与知识点关联、课程列表归属、C++17 示例编译及综合例题运行。
- 首轮 CI 的 Ruff import-sort 检查发现测试文件导入区格式问题，已修复并重新触发 CI；截至本记录更新时尚未完成全部 CI 验收，PR 不得合并。
- 即使 PR #60 通过，也只交付一节提高级课程；提高级其余知识点、NOI 级正文和题目映射仍需继续逐项完成。

### 2026-12-19：提高级首节 STL 迭代器课程合并

- PR #60 已 squash 合并至 `main`，合并提交 `902133e5fea3250a597150452734de5bab65a0f2`。
- 新增提高级 `intermediate.cpp.stl_iterators.lesson-01`，对应 CCF-NOI-2025 第 19 页、难度系数 5；正文涵盖容器与迭代器、左闭右开区间、解引用与移动、只读迭代器、标准算法迭代器要求及 vector 迭代器失效。
- 课程包含 7 个完整 C++17 示例、分层原创练习、常见错误和掌握标准；新增测试逐一编译所有示例并运行综合例题。
- PR HEAD `79fb1fe13a86517fe47fdd8330d906dc87f092af` 的 push CI run `50440663783` 与 pull_request CI run `50440661812` 的 backend、frontend、container-images 三项全部 success。
- 新增提高级课程使全站已发布课程总数从 74 增至 75；两个学习档案测试已改为动态读取已发布课程数，避免新增课程时旧断言失效。
- 当前课程正文为入门级 74 节 + 提高级 1 节；NOI 级正文尚未开始形成完整覆盖。用户 Windows 本机和真实课堂验证尚未进行。

### 2026-12-19：提高级第二节关联式 STL 课程合并

- PR #61 已 squash 合并至 `main`，合并提交 `6adcbd6eb3059e349ed969ac8ce45698dab5e2ca`。
- 新增提高级 `intermediate.cpp.stl_associative.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 5；覆盖 set、multiset、map、multimap、键唯一性、重复键、find/count/erase、map 的 operator[] 插入语义和 multimap::equal_range。
- 课程包含 8 个完整 C++17 示例、3 道分层原创练习、常见错误和掌握标准；明确区分多容器 count(key)/erase(key) 的 O(log n + k) 复杂度，避免错误地将所有操作描述为 O(log n)。
- PR HEAD `0163829c36316f0288bf6a871bc80700b9791988` 的 push CI run `50441472752` 与 pull_request CI run `50441468147` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、C++17 示例编译与综合例题运行、数据库迁移和容器健康检查通过。
- 迭代器课与关联式容器课的同阶段导航已连接；全站已发布课程总数为 76（入门级 74 + 提高级 2）。
- 当前提高级仍只有 2 节正文，其他提高级知识点与 NOI 级课程正文尚未完成；用户 Windows 本机和真实课堂验收尚未进行。

### 2026-12-19：提高级第三节 deque 与 priority_queue 课程合并

- PR #62 已 squash 合并至 `main`，合并提交 `033d629719053c260bde52568f05b0b712df1c84`。
- 新增提高级 `intermediate.cpp.stl_deque.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 5；覆盖 deque 两端操作、随机访问与非连续存储、中间操作复杂度，以及 priority_queue 大顶堆/小顶堆、top/push/pop 和空队列安全访问。
- 课程包含 7 个完整 C++17 示例、3 道分层原创练习、常见错误和掌握标准；所有示例纳入编译测试，优先队列综合例题纳入运行测试。
- PR HEAD `22eeb92683b4ca9f1fc3fdeff4639d68586efdad` 的 push CI run `50441997651` 与 pull_request CI run `50441993742` 的 backend、frontend、container-images 三项全部 success；Ruff、后端完整测试、C++17 示例编译/运行、数据库迁移和容器 non-root/健康检查通过。
- 同阶段导航已连接：迭代器 → 关联式容器 → 双端队列与优先队列。全站已发布课程总数为 77（入门级 74 + 提高级 3）。
- 提高级仍有其他知识点待补，NOI 级课程正文尚未形成覆盖；真实课堂与用户 Windows 本机验收尚未进行。

### 2026-12-19：提高级第四节单调队列课程合并

- PR #63 已 squash 合并至 `main`，合并提交 `04a18fd57b1e2b82b54a2508e859abe4766e8924`。
- 新增提高级 `intermediate.ds.monotonic_queue.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 5；以滑动窗口最大值为主线，讲解候选下标、过期删除、队尾支配淘汰、正确性不变式和 O(n) 均摊复杂度，并扩展到滑动窗口最小值。
- 课程包含 8 个教学章节、7 个完整 C++17 示例、3 道分层原创练习、常见错误和掌握标准；新增测试编译全部代码示例并运行综合滑动窗口最大值样例。
- PR HEAD `e9cef04cf8db2fae59e70c32631eda091952522b` 的 push CI run `50442495341` 与 pull_request CI run `50442451108` 的 backend、frontend、container-images 三项全部 success；Ruff、后端完整测试、C++17 编译/运行、数据库迁移和容器健康检查通过。
- 提高级同阶段导航现为：STL 迭代器 → 关联式 STL 容器 → deque 与 priority_queue → 单调队列。全站已发布课程总数为 78（入门级 74 + 提高级 4）。
- 提高级其余知识点与 NOI 级正文仍需持续补齐；尚未进行用户 Windows 本机或真实课堂验收。

### 2026-12-19：提高级第五节堆与优先队列进阶课程合并

- PR #64 已 squash 合并至 `main`，合并提交 `7357a7cef5f740552b64a9bdd90102fd375e9160`。
- 新增提高级 `intermediate.ds.priority_queue.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 6；覆盖完全二叉树数组下标、堆序性质、priority_queue 接口复杂度、greater 小顶堆、自定义多字段比较器与稳定次序、Top-K/第 K 大元素和任意删除限制。
- 课程包含 8 个教学章节、7 个完整 C++17 示例、3 道分层原创练习、常见错误和掌握标准；新增测试逐例编译并运行第 K 大元素综合例题。
- PR HEAD `5511ae2f8dfcbf1f75509a0564915b93c6862606` 的 push CI run `50442908193` 与 pull_request CI run `50442871186` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、C++17 编译/运行、数据库迁移和容器健康检查通过。
- 提高级同阶段课程导航现为：STL 迭代器 → 关联式 STL 容器 → deque 与 priority_queue → 单调队列 → 堆与优先队列进阶。全站已发布课程总数为 79（入门级 74 + 提高级 5）。
- 提高级其他知识点与 NOI 级课程正文仍待继续补齐；用户 Windows 本机和真实课堂验收尚未进行。

### 2026-12-19：提高级第六节 ST 表课程合并

- PR #65 已 squash 合并至 `main`，合并提交 `20a1b5671e972f47f6ea9fcb19ea54c062e3be38`。
- 新增提高级 `intermediate.ds.sparse_table.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 6；覆盖幂次区间状态定义、递推、floor(log2) 预处理、两个重叠区间的 O(1) 查询、min/max/gcd 的幂等性，以及区间和不适用原因和静态数组限制。
- 课程包含 8 个教学章节、7 个 C++17 示例、3 道分层原创练习、常见错误和掌握标准。测试不仅编译每个代码示例，还逐一运行带样例的示例并核对输出；综合区间最小值查询另有完整输入输出回归。
- PR HEAD `54646919d3831f5bfa4bd55f1cbffe10c3684b29` 的 pull_request CI run `50443444405` 与 push CI run `50443440494` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、所有 ST 表示例编译与样例运行、数据库迁移和容器健康检查通过。
- 全站已发布课程总数为 80（入门级 74 + 提高级 6）。提高级同阶段课程已覆盖迭代器、关联式容器、deque/priority_queue、单调队列、堆与优先队列进阶、ST 表；提高级其余知识点和 NOI 级正文仍需补齐。
- 尚未进行用户 Windows 本机或真实课堂验收。

### 2026-12-19：提高级第七节并查集课程合并

- PR #66 已 squash 合并至 `main`，合并提交 `9fba709dcddea06c65ad1c42aeba3d7bf9dfc95b`。
- 新增提高级 `intermediate.ds.dsu.lesson-01`，对应 CCF-NOI-2025 第 20 页、难度系数 6；覆盖 parent 森林、代表元、find、路径压缩、unite、按大小合并、集合大小与连通分量、无向图连通性和环判断，并明确普通并查集不支持集合拆分。
- 课程包含 8 个教学章节、7 个完整 C++17 示例、3 道分层原创练习、常见错误和掌握标准；测试逐例编译并运行所有带样例代码，另有综合连通性输入输出回归。
- PR HEAD `74344b863569a9154e2752b96a19576cd9a8f068` 的 push CI run `50444201150` 与 pull_request CI run `50444229150` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、C++17 示例编译/运行、数据库迁移和容器健康检查通过。
- 全站已发布课程总数为 81（入门级 74 + 提高级 7）。提高级数据结构链条已覆盖迭代器、关联式容器、deque/priority_queue、单调队列、堆与优先队列进阶、ST 表、并查集；线段树、图论、动态规划等其余提高级知识点与 NOI 级正文仍待补齐。
- 尚未进行用户 Windows 本机或真实课堂验收。

### 2026-12-19：提高级第八节线段树课程合并

- PR #67 已 squash 合并至 `main`，合并提交 `6cc0fcc47a9cd68ab54180c10e1591b4e85dbe16`。
- 新增提高级 `intermediate.ds.segment_tree.lesson-01`，对应 CCF-NOI-2025 第 21 页、难度系数 6；覆盖区间节点、递归建树、完全/部分覆盖查询、单点赋值、向上合并及复杂度，明确区间修改和懒标记属于后续内容。
- 课程包含 8 个教学章节、7 个 C++17 示例、3 道分层原创练习、常见错误和掌握标准；测试逐例编译并运行所有带样例代码，综合区间查询/单点修改样例另有回归。
- PR HEAD `586ece0f3d1d6e73b2a297f635a0d9f207a63738` 的 pull_request CI run `50444833307` 与 push CI run `50444829295` 的 backend、frontend、container-images 三项全部 success；Ruff、完整后端测试、C++17 示例编译/运行、数据库迁移和容器健康检查通过。
- 全站已发布课程总数为 82（入门级 74 + 提高级 8）。提高级数据结构链条已覆盖 STL 迭代器、关联式容器、deque/priority_queue、单调队列、堆与优先队列、ST 表、并查集和线段树；Trie、图论、动态规划等仍待补齐。
- 尚未进行用户 Windows 本机或真实课堂验收。



### 2026-12-22：认证与课程学习平台集成 main

- PR #71 已合并至 `main`，合并提交 `f0ca576be7fb63d525fff0e3ac2be14cd29302a4`；该提交以当前 main 为第一父提交、平台功能集成为第二父提交，保留 main 现有中级课程、竞赛计分与 Runner Gateway 变更。
- 集成栈按依赖顺序合并：PR #20、#19、#18、#15、#14、#13、#12、#11、#10、#9、#8、#6、#5、#4、#3；冲突型旧草稿 PR #70 已关闭，由经过三方内容核对的新集成 PR #71 替代。
- 已进入 main 的能力包括：用户/角色模型、用户名规范化、Argon2id 密码哈希与认证、服务端可撤销会话、CSRF 双提交与严格 Origin 校验、HttpOnly Cookie 策略、Redis 用户名/IP 双维度登录限流、内部账号创建、2025 NOI 课程目录、入门级 C++ 课程、学生课程学习进度、到期错题队列、按 NOI 知识点精确匹配已发布题目的课程练习区、教师题目审核状态可见性。
- 主分支同步时保留了 main 独有的提高级课程、竞赛计分和 Runner Gateway 文件；合并后保留 76 节入门课程与现有提高级课程内容。课程目录当前 beginner 知识点基线为 75（含新增高精度整数与简单区间 DP），课程节数与知识点数不是同一指标。
- 集成修复包含：恢复课程题目类型 `LessonProblem`；补齐区间 DP 课程注册导入并按 Ruff 规则排序；将 beginner 知识点测试基线更新为 75；合并课堂/学习/课程测试时保留 main 的动态课程总数断言。
- PR #71 最新 HEAD `d38435d2a182e1a8be5df48646cf4d554f9a8722` 的完整 CI run #2043 全部 success：后端 548 passed、1 warning；前端 ESLint、TypeScript、生产构建通过；Compose、镜像构建、non-root 和全栈健康检查通过。
- main 合并提交 `f0ca576be7fb63d525fff0e3ac2be14cd29302a4` 的 post-merge CI run #2045 全部 success：后端 548 passed、1 warning；前端和容器作业全部通过。
- 课程练习映射仍按已发布题目版本与 NOI knowledge_point_id 精确匹配；未逐题核验的洛谷题号继续留空，不得声称所有课程知识点已有合格练习。
- 生产 Runner 服务端、独立沙箱监督器、资源/网络/文件系统限制和对抗测试尚未完成；学生代码执行保持关闭，`ALLOW_PROBLEM_PUBLICATION=false` 保持不变。CI 通过不等于 Windows 本机或真实课堂验收。


### 2026-12-24：提高级 Trie 课程合入 main

- PR #72 已 squash 合并至 `main`，merge commit `d5b2d464969c649da596deaa1ab927a52dfc5b3a`。
- 合并前最新 HEAD `40ccb05337f78ffc2508305aa93a3b4fd888446b` 的 CI run #2077 三个 Job 全部 success：backend、frontend、container-images。此前格式门禁发现的问题均已修复；以该成功 HEAD 为验收依据。
- 新增提高级 Trie 课程：2025 CCF-NOI 大纲第 21 页、难度系数 6；8 个章节，覆盖 Trie 节点与边、插入、完整单词/前缀查询、重复计数、字符集边界、vector 扩容安全与复杂度；未核验洛谷映射保持空值。
- 下一项平衡树课程已在当前 main 上重新建立分支 `feat/intermediate-balanced-trees-mainline-v3`，避免 squash 合并后堆叠分支祖先关系不一致。该课程覆盖 AVL/Treap/Splay 思想，并提供可执行 Treap 实现和子树大小统计测试；尚未合并。


- PR #77 首轮完整后端测试结果为 556 passed、1 failed；唯一失败是 Trie 课程原测试把 `next_lesson_id` 固定断言为 `None`，新增平衡树后导航应指向下一课。已将回归断言更新为 `intermediate.ds.balanced_trees.lesson-01`，不涉及业务逻辑缺陷；修复提交 `1342ddd635e6e3a949c355a50a7d71b810fd443c`，等待最新 CI 重跑。


- PR #77 修复后的 HEAD `2efbb9f26b3d83e3e8573af403e118f69852b8fa` 对应 CI run #2111 已全部通过：backend 557 passed、1 warning；Ruff 检查与格式检查通过；PostgreSQL Alembic migration 验证通过；frontend 格式/类型/生产构建通过；container-images 的 non-root 与 Compose 健康检查通过。前一轮唯一导航断言失败已由本轮完整测试覆盖并通过。


### 2026-12-24：提高级平衡树课程合入 main

- PR #77 已 squash 合并至 `main`，merge commit `90770214d0fc2a2f36642e40090f7eaf2629a4a0`。
- PR #77 最新 HEAD `fc6788ccbf968c1bbba3dafb389476be203bdf57` 的 CI run #2113 三个 Job 全部 success：backend 557 passed、1 warning；Ruff；PostgreSQL migration；frontend；container non-root 与 Compose 健康检查均通过。
- 首轮测试中发现 Trie 导航旧断言与新增下一课冲突，已更新为指向平衡树课程；完整后端测试复跑通过。PR #72 合并后的 post-merge CI run #2095 也全部 success。
- 新增提高级平衡树课程，对应 CCF-NOI-2025 第 21 页、难度系数 8；覆盖普通 BST 退化、旋转、AVL/Treap/Splay 的平衡思想差异，以及支持重复键值、插入/删除、子树大小、第 k 小和排名查询的完整 Treap C++17 实现。课程 8 章、3 道分层原创练习、8 类常见错误和掌握检查；洛谷映射保持空值。
- 下一项图连通性课程已基于当前 main 建立分支 `feat/intermediate-graph-connectivity-mainline-v4`，避免 squash 后旧堆叠分支差异。正文涵盖连通分量、二分图、强连通分量和 Kosaraju，并增加奇环、自环、多分量与单向可达的边界测试。


### 2026-12-24：提高级图连通性课程合入 main

- PR #79 已 squash 合并至 `main`，merge commit `9d01a2d6c34bad048b04e97ec62b165c46508694`。
- 合并前 HEAD `e2b22b92d39f24db711c9bb3539724644e630f7d` 的 CI run #2125 三个 Job 全部 success：backend 561 passed、1 warning；Ruff 检查与格式检查通过；PostgreSQL migration 验证通过；frontend 格式/类型/生产构建通过；container non-root 与 Compose 健康检查通过。
- 本课对应 CCF-NOI-2025 第 21 页、难度系数 6，覆盖无向图连通分量、DFS/BFS、并查集加边维护、二分图二染色与奇环等价关系、有向图强连通分量及 Kosaraju。4 个 C++17 示例均纳入编译/样例测试；额外回归覆盖三角奇环、自环、多个连通分量和有向单向链。
- 本课与前序提高级数据结构课程导航相连：Trie → 平衡树 → 图连通性。洛谷映射继续保持空值，待逐题核验后再填入。
- PR #72（Trie）与 PR #77（平衡树）已先后合入；PR #79（图连通性）现已合入。课程内容合入不代表整个提高级或 NOI 级大纲已完成，后续仍需继续补齐最短路、最小生成树、动态规划等知识点，并完成教师试讲和课堂验收。


### 2026-12-24：图连通性合入，最短路课程开发

- 图连通性课程 PR #79 已合并至 `main`，合并提交 `9d01a2d6c34bad048b04e97ec62b165c46508694`。该版本修正了边界测试输入的换行转义问题，CI run #2129 全部通过；后端 561 passed、1 warning，前端与容器镜像检查通过，数据库迁移通过。
- 旧堆叠 PR #78 已关闭，不作为正式交付；图连通性正式合并以 PR #79 为准。记录合并结果的文档 PR #80 已合并，提交 `ec0d4e8925a1ea881a60b549401bd8646ec2e3de`。
- 当前在分支 `feat/intermediate-shortest-paths-mainline-v1` 开发提高级最短路课程，对应已有知识点 `intermediate.graph.shortest_paths`，CCF-NOI-2025 第 22 页、难度系数 6。课程覆盖松弛、堆优化 Dijkstra、Bellman-Ford、SPFA、负权环、路径还原、算法选型与边界条件；洛谷映射未逐题核验，保持空值。


### 2026-12-24：最短路课程合入，最小生成树课程开发

- 提高级最短路课程 PR #81 已 squash 合并，合并提交 `57d21a09621d089bd6c50043492f007d7ff12614`。CI run #2140 全部通过：后端 565 passed、1 warning；Ruff 检查与格式检查、Alembic migration、前端构建和容器 non-root/Compose 健康检查全部通过。
- 最短路课程对齐 CCF-NOI-2025 第 22 页、难度系数 6；完整覆盖松弛、堆优化 Dijkstra、Bellman-Ford、SPFA、负权环、路径还原和算法选型。测试包含零权边、过期堆状态、可达/不可达负权环；SPFA 最坏 O(VE) 已明确说明。
- 当前分支 `feat/intermediate-mst-mainline-v1` 开发同页最小生成树课程，对齐已有知识点 `intermediate.graph.mst`（难度 6）。覆盖生成树、割性质、Kruskal+并查集、Prim+小根堆、负权边、不连通图和复杂度；洛谷映射待逐题核验，暂不填入。


### 2026-12-24：最小生成树课程合入，KMP 课程开发

- 提高级最小生成树课程 PR #82 已 squash 合并，合并提交 `508a81df89285ab53b5c89a5da8c48db977ded33`。CI run #2147 全部通过：后端 569 passed、1 warning；Ruff、Alembic migration、前端构建、容器 non-root 和 Compose 健康检查通过。
- 最小生成树课程对齐 CCF-NOI-2025 第 22 页、难度系数 6；覆盖生成树、割性质、Kruskal+并查集、Prim+小根堆、负权边、不连通图和复杂度。测试覆盖负权边、不连通图及单顶点图。
- 当前分支 `feat/intermediate-kmp-mainline-v1` 开发 KMP 字符串匹配课程，对齐已有知识点 `intermediate.algorithm.kmp`（第 22 页、难度 6）。重点为 border、前缀函数、失配回退、重叠匹配、O(n+m) 复杂度和 0/1-based 位置处理；洛谷映射待逐题核验。


### 2026-12-24：KMP 课程合入，Manacher 课程开发

- 提高级 KMP 课程 PR #83 已 squash 合并，合并提交 `10533b8003043cb35bb760d48038b0d775900311`。CI run #2154 全部通过：后端 573 passed、1 warning；Ruff、Alembic migration、前端构建、容器 non-root 和 Compose 健康检查通过。
- KMP 课程对齐 CCF-NOI-2025 第 22 页、难度系数 6；覆盖 border、前缀函数、失配回退、重叠匹配与 O(n+m) 复杂度，测试验证重复前缀、重叠匹配、模式串过长和无匹配。
- 当前分支 `feat/intermediate-manacher-mainline-v1` 开发 Manacher 课程，对齐已有知识点 `intermediate.algorithm.manacher`（第 22 页、难度 7）。覆盖奇偶半径 d1/d2、最右回文区间、镜像复用、最长回文子串和回文子串计数；洛谷映射待逐题核验。


### 2026-12-24：Manacher 课程合入，动态规划优化课程开发

- 提高级 Manacher 课程 PR #84 已 squash 合并，合并提交 `b623fb9a1c8ed9b9a05f91a2d954f5b872a124cc`。CI run #2162 全部通过：后端 577 passed、1 warning；Ruff、Alembic migration、前端构建、容器 non-root 和 Compose 健康检查通过。
- Manacher 课程对齐 CCF-NOI-2025 第 22 页、难度系数 7；覆盖奇偶半径 d1/d2、最右回文区间、镜像复用、最长回文子串和回文子串计数。对半径和最长答案做了短字符串穷举核验，C++ 示例由 CI 编译运行。
- 当前分支 `feat/intermediate-dp-optimization-mainline-v1` 开发动态规划优化课程，对齐已有知识点 `intermediate.algorithm.dp_optimization`（第 23 页、难度 7）。覆盖 bitmask 状态压缩、Hamilton 路径 DP、有界背包单调队列优化、滚动数组与前缀和；避免重复讲授基础 0/1 背包一维压缩。

### 2026-12-24：动态规划优化课程合入后边界修复

- PR #85 已于 `a037fa5d51e2c7f05ea78d40133643c0c106633d` 合并；复核 Hamilton 负边权用例时逐条计算两条合法路径：0→1→2 的代价为 -2+3=1，0→2→1 的代价为 4+(-1)=3，因此原期望值 1 正确。此前临时改成 -3 的断言已撤销。
- 在 main 后续修复分支中更正该断言，并为 Hamilton 示例增加 1≤n≤18 输入守卫，避免 n=0 越界和超范围位移/内存分配；正文同步明确约束。 有界背包示例也校验 n≥0、capacity≥0、weight>0、count≥0，避免负容量分配、零重量除零和负数量；相应边界测试已补充。
- 当前修复包含 Hamilton 输入范围守卫、有界背包输入守卫（n≥0、capacity≥0、weight>0、count≥0）及无效输入回归；最新测试断言恢复为正确值 1。待 PR CI 验证后合并。

### 2026-12-24：NOI 级面向对象程序设计课程

- 新增 `noi.cpp.oop.lesson-01`，对应 CCF-NOI-2025 第 26 页、难度系数 8；围绕职责、对象不变量、封装、构造/析构、RAII、const、组合、继承、override、抽象类、多态、虚析构函数、对象切片和智能指针组织 8 个教学章节。
- 配套 3 个完整 C++17 示例（封装账户、组合球队、Shape 运行时多态），3 道分层设计练习、11 类常见错误及 14 项掌握检查。
- 已加入课程注册表；洛谷题目映射保持空值，待逐题核验。编译运行测试随 PR CI 执行。
- 当前分支 `feat/noi-object-oriented-programming`，等待 CI 验证。 首轮 CI 的 Python lint 通过、format 检查发现教学数据末尾逗号与测试函数空行不符合 Ruff 规范，已按检查差异修正；最新提交等待 CI。

### 2026-12-24：正式版范围扩展与课程进展

- 用户确认 HanboweiOJ 唯一最终交付目标为正式可用版；正式版规划目标仍为 2027-01-31，属于计划目标而非上线保证，安全与正确性验收不得因日期压缩。
- 新增正式版需求：学员课时管理。设计基线见 `docs/LESSON_HOUR_MANAGEMENT_DESIGN.md`，涵盖学员课时账户、课时包、追加式流水、排课、签到、消课、请假/缺勤/补课规则、统计与审计。首版不接在线支付；课时账本与学习进度严格分离。当前仅完成需求与领域设计文档，功能尚未实现。
- PR #89（NOI 级面向对象程序设计课程）已 squash 合并，merge commit `965d13784e5685e6cae695d3dc8973eb618feaf1`；其 pull_request CI run #2250（run ID `51498582559`）backend、frontend、container-images 全部 success。
- PR #90（提高级线性代数与概率论课程）首次后端测试 586 passed、1 failed；唯一失败定位为贝叶斯示例调用 `std::isfinite` 却缺少 `<cmath>`。已在分支 `feat/intermediate-math-foundations` 补入头文件，修复提交 `bf931208a4abe8277bcd4ac8580ba381dbed9530`，CI run #2252 正在运行；未通过前不合并。
- 学生代码仍不得在 API 或普通 worker 主机执行；生产 Runner、独立隔离执行环境、资源限制与对抗验收仍是正式开放评测的硬门槛。


### 2026-12-24：提高级数学基础课程移植到最新主线

- 因 PR #90 的基础提交早于 PR #89/#91，已将其线性代数与概率论课程、配套测试及注册表变更移植到最新 main，避免旧分支合并冲突。
- 概率论示例已包含 `<cmath>`，修复此前 CI 定位的 `std::isfinite` 编译缺失。
- 新分支 `feat/intermediate-math-foundations-mainline`，等待新主线 PR 的完整 CI；旧 PR #90 暂不作为可合并交付。


### 2026-12-24：学员课时账本首个后端实现切片

- 新分支 `feat/lesson-hour-ledger-core` 开始实现课时管理，不再停留于设计文档。
- 首切片包括：学员课时账户、课时包、追加式课时流水；单位采用整数最小单位（units），避免浮点误差；管理员登记购买/赠送/调整课时；学生本人、管理员及其授权班级教师可读取余额与流水。
- 写入时账户余额、课时包和流水在同一事务内提交；流水具有唯一幂等键，重复请求不会重复入账；流水不提供修改/删除接口。
- 当前切片不包含消课、排课、签到、补课及支付，需在后续切片实现并通过规则配置后才能用于正式运营。


### 2026-12-24：课时管理首切片扩展为可操作页面

- 后端首切片包含学员账户、课时包、追加式流水和分钟单位余额；管理员可登记购买/赠送/正向调整，学生本人、管理员及其授权班级教师可读取余额与最近流水。
- 新增 `/lesson-hours` 页面并从工作台导航进入：学生查看本人余额/课时包/流水；教师按学员 ID 查询授权学员；管理员查询学员并登记课时包。界面以小时展示、后端以整数分钟记账。
- 已确认并暂缓课时包到期字段的写入和展示：在消课时的到期扣减/失效规则尚未实现前，不允许界面制造“已到期但余额仍可用”的错误账务认知。到期能力待后续流水核销服务一并实现。
- PR #92 最新提交为 `0bb933295224e0f8adda655359f32c618a382f00`；早期 CI 已发现并定位迁移文件 Ruff import-order 问题，已修正。最近代码更新触发的 CI 仍需完成 backend、frontend、container-images 全部检查后方可合并；此前被新提交取消的运行不作为验收结果。
- 下一切片：完成并发安全的消课服务（签到与扣减原子化、幂等键、余额不足保护、追加反向流水），再扩展排课/请假/补课规则；到期逻辑与消课一起实现。


- 后续切片已在同一 PR 中实现：课次排期、教师时间冲突检测、创建课次时为班级当前有效学员生成待确认出勤记录；教师/管理员可确认出勤、请假或缺勤。
- 确认实际出勤时，课时账户扣减、追加负数流水、出勤状态与确认人/时间在同一事务内写入；重复确认幂等；余额不足拒绝确认；请假/缺勤不自动扣课。已消课记录禁止直接改为其他状态，纠错需后续补偿流水机制。
- 新增迁移 `0016_lesson_sessions_attendance`、课次/出勤模型和接口测试；`/lesson-hours` 页面增加班级排课、课次列表和出勤操作。课时账本在 PostgreSQL 通过触发器拒绝 UPDATE/DELETE。
- 目前尚未完成补课关联、退课/撤销的反向流水、机构级请假/缺勤规则配置、课时包到期分摊核销、导出报表及学生课表视图。PR #92 最新代码等待 CI 队列执行；只有 backend、frontend、container-images 全部成功才合并。


### 2026-12-24：课时管理端到端首阶段合并（PR #94）

- PR #94 已 squash 合并至 `main`，merge commit `f629cf1dc73e7c735efe1699a0ef52f2818e3d21`。
- 本阶段包含学员课时账户、课时包、分钟单位追加式账本、管理员登记、学生/教师授权查询，以及班级课次排期、出勤确认和出勤时原子扣课；教师时间冲突检测、余额不足保护和幂等处理一并纳入。
- 最新合并提交对应 CI run `51523676858`：backend、frontend、container-images 三个 Job 全部 success；包含 Ruff、后端测试、数据库迁移验证、前端类型/格式/生产构建、镜像非 root 与 Compose 健康检查。
- 并发安全补强：课时登记先锁定学生记录，再执行幂等检查与账户写入，避免同一学生首次建账时并发重复入账；账本 PostgreSQL 触发器使用合法 dollar-quoted 函数体。
- 明确未完成：课时包到期分摊核销、补课关联、退课/撤销补偿流水、机构级请假/缺勤规则、报表导出和学生课表视图。当前请假/缺勤不自动扣课；不得将其描述为已配置机构规则。
- 生产 C++17 评测仍未开放：当前仅有 Runner 客户端、HMAC/防重放认证原语和 worker 控制面；尚无独立生产 Runner HTTP 服务与满足威胁模型的沙箱监督器。禁止在 API 或普通 worker 主机执行学生代码。


### 2026-12-24：P0领域实现基线复核（更新 Issue #23）

对照当前 `main` 源码复核，Issue #23 中 2026-12-03 的“尚未形成可运行实现”描述已过时，当前集成状态如下：

- **题库领域**：已有 Problem、ProblemVersion、TestPackage、TestPackageReview 模型；题目 API、测试包审核状态及题目发布边界已建立。题目包格式规范位于 `docs/PROBLEM_FORMAT.md`。
- **提交与判题控制面**：已有 Submission、SubmissionTestResult、JudgeJob 模型；提交 API、提交状态转换、队列、worker claim token、重试/幂等控制及 worker 入口已纳入主线。学生代码仍未在普通 API/worker 主机执行。
- **班级与作业**：已有 Classroom、ClassroomMembership、Assignment 模型及课堂/作业路由；班级学习视图、作业提交路径已存在。
- **比赛**：已有 Contest、ContestProblem、ContestParticipant、ContestProblemScore 模型和比赛 API；独立计分模块覆盖 OI/ACM 计分配置与版本化，相关自动化测试已存在。
- **学习分析**：已有错题记录、课程进度模型及班级学习视图；分析准确性仍须持续以真实提交数据验证。
- **部署**：Compose 已包含 API、Web、PostgreSQL、Redis、judge-worker 服务；judge-worker 不是可信隔离执行环境。
- **尚未通过生产验收的核心门槛**：独立生产 Runner HTTP 服务、独立隔离执行主机/沙箱监督器、网络与资源限制对抗验收、Runner 凭据运维、生产级端到端 C++17 评测。现有 `runner_gateway_http.py` 是请求认证/解析适配原语，不是可对外提供任务执行的生产 Runner 服务。必须继续 fail closed，不得在 API 或普通 worker 中执行不可信学生代码。
- **课时管理**：PR #94 已合并，首阶段账户/课时包/不可变流水/排课/签到消课已进入主线；管理员补偿流水撤销能力在 PR #95 中等待完整 CI，未合并前不计入主线完成项。

后续执行顺序：先完成 PR #95 的 CI 与审查；随后优先推进生产隔离 Runner 的独立部署与威胁模型验收，再完成课时补偿/补课规则和课程—练习题核验。此基线取代 Issue #23 中旧的“只有设计文档、没有领域模型”描述；Issue #23 保持开放，直到正式判题安全验收及相关领域验收全部完成。


### 2026-12-24：课程—洛谷练习映射现状复核（Issue #34）

- 主线已有集中式映射目录 `backend/app/lesson_problem_mappings.py`：当前登记 10 节入门级课程、19 道不同的洛谷题目，均标注 verification_status、题号/标题/链接、推荐层次、本站教学分层依据、推荐理由和学习目标。
- 自动化测试已覆盖：已审核映射必须关联正确课程；未审核映射不得返回学生端；题目 ID 不重复且课程引用有效。
- 课程接口按课程知识点关联本站已发布题目；未经发布的题目不对学生展示。
- 当前映射仍只覆盖入门级的部分课程，不能把“有 19 道已登记题目”表述为练习题体系已完成。其余课程（包括提高级与 NOI 级）仍需逐项核验；没有合适题目的课程应明确留空并说明原因，不得为覆盖率凑题。
- 下一步继续补齐入门级未映射课程的候选审查，再按提高级、NOI 级逐阶段扩展；每次只将官方题目页真实核验且知识点匹配的题目加入 verified 目录。


### 2026-12-24：课时误记出勤的管理员补偿流水（PR #96，待 CI）

- 新增迁移 `0017_lesson_attendance_reversals`，在出勤记录中保存唯一的反向流水引用；原消课流水仍不可修改或删除。
- 新增管理员专用撤销接口：只允许撤销已有的实际消课记录，按原消课分钟数生成正向 `reversal` 流水，原子恢复账户余额并将该出勤记录标记为 `cancelled`。
- 通过锁定出勤记录和课时账户串行化并发撤销；重复请求读取原补偿流水，不重复退款；缺少原消费流水或账户关系不一致时拒绝操作。
- 撤销审计独立记录 reversed_by/reversed_at，不覆盖原出勤 confirmed_by/confirmed_at；学生课次历史在撤销后显示 consumed=false、reversed=true。
- 教师不能执行账务撤销；必须提供撤销原因，原因写入追加式流水。
- 已新增管理员撤销、余额恢复、重复请求幂等、账本正反两条流水及教师越权拒绝测试；学生课次历史在撤销后显示 consumed=false、reversed=true，避免继续把已退款课时显示为已消课。该功能尚未合并，必须等待完整 CI。


### 2026-12-24：课时撤销审计与练习映射修复

- PR #96 已 squash 合并至 `main`，merge commit `3c5b1433571e0c5fd5e0fc20bd65fe8acf3aad8e`。最新 HEAD `ffe2b7b83fa862fd8e054b5afc46c38e65af5765` 对应 pull_request 与 push CI 均全部 success；管理员撤销误记出勤通过追加补偿流水恢复余额，保留原始确认审计并支持幂等重试。
- PR #97（洛谷 P1001 输入输出练习映射）首次完整后端测试为 594 passed、1 failed；唯一失败是测试要求推荐理由明确出现 `a + b`，而文案只写“它们的和”。已在 PR 分支将推荐理由补充为显式计算表达式，修复提交 `1d79eba8353f4754b9a17ee074ad8cca773846fe`，新 CI run #51528333217 已触发，等待后端、前端、容器三项通过后合并。
- 当前洛谷映射目录在合并 PR #97 前为 19 条已核验记录；PR #97 合并后应为 20 条。入门级 76 节、提高级 18 节、NOI 级 1 节，共 95 节已发布课程；课程数量不等于 2025 NOI 大纲覆盖率，覆盖矩阵与教师审校仍未完成。
- 课时账本现有追加式流水、排课、签到消课及管理员误记撤销；仍未完成课时包到期FIFO核销、补课关联、机构规则配置、统计导出等，不得宣称课时管理全功能完成。
- 生产 C++17 判题仍是正式版最大安全门槛：没有独立生产 Runner HTTP 服务及经对抗验收的隔离沙箱，学生代码不得在 API 或普通 worker 主机执行；队列状态不得冒充 AC/WA。


### 2026-12-24：洛谷 P1001 映射合入与课时 FIFO 设计基线

- PR #100（`content: add verified P1001 practice mapping`）已 squash 合并至 main，merge commit `72deda9fc4baa691ef680ac19ed3501c1b92a466`。对应 head SHA `67944f7a3ea9b45e065d6b38da57e1aa7e7bf4da` 的 CI run #2431（ID `51529031640`）已完成且全部成功。
- 入门级输入输出课程新增洛谷 P1001（A+B Problem）已核验映射；测试覆盖题号、标题、本站练习分层、负数和 `a + b` 推荐理由。主线映射目录当前有 20 个不同题号，仍仅覆盖部分课程。
- PR #99（`docs: design FIFO lesson-hour expiry and package allocation`）已合并，merge commit `ab7e3f813771715efe6e83b252b84321ab4d2341`。该 PR 是设计基线，不启用运行时到期扣减；设计要求按课时包分配和 FIFO 核销，撤销时恢复原消费包分配，并禁止猜测重建历史消费的包归属。历史账本无法可靠归因时必须显式迁移/对账，不能臆造。
- PR #96 已合并（merge commit `3c5b1433571e0c5fd5e0fc20bd65fe8acf3aad8e`），管理员误记出勤撤销通过追加式 reversal 流水恢复余额，保留原始确认审计并支持幂等重试。
- 课程当前统计口径为入门级 76 节、提高级 18 节、NOI 级 1 节，共 95 节；这不是大纲完整覆盖证明。详见 `docs/LESSON_COVERAGE_AUDIT.md` 的 2026-12-24 最新更正。
- 正式 C++17 判题仍未通过生产安全验收：独立 Runner 服务、独立隔离执行主机/监督器、资源和网络限制对抗测试、凭据运维与端到端验收均未完成。继续 fail closed，禁止 API/普通 worker 执行学生代码。
- 后续优先：实现课时包分配与 FIFO 核销运行时能力（先完成历史数据安全迁移方案和事务/并发测试，再开放到期字段）；完善补课关联与机构规则；推进独立隔离 Runner 的生产实现和威胁模型验收。


### 2026-12-24：生产 Runner 部署边界核查

- 已对照 main 的 `compose.yaml` 与 Runner 认证/客户端代码，补充 `docs/ISOLATED_JUDGE_RUNNER_DESIGN.md` 第 10 节。
- 当前 `judge-worker` 仅是受限的可信控制器：read-only root、drop capabilities、no-new-privileges、PID/内存/CPU限制及只读测试包挂载已配置；这些不构成学生代码沙箱。
- `judge_control` 目前是普通 bridge，未启用内部网络隔离，且 DB/API 也接入该网络；没有 Runner gateway 或 sandbox supervisor 服务。worker 的 HTTPS client 与密钥环境变量仅表示客户端配置，不代表远端 Runner 已部署。
- 不应直接将共享网络改成 internal，以免破坏到独立 Runner 的受控 HTTPS 连接。生产方案必须设计独立 trust zone、窄范围 allowlist/private transport，并在执行节点对学生程序实施网络禁用。
- 正式执行开放前仍需独立 Runner 主机、sandbox supervisor、key-id/密钥轮换、固定工具链镜像、节点网络策略及真实主机上的资源/网络/清理/防重放/租约围栏对抗验收。继续 fail closed。


### 2026-12-24：课程练习映射覆盖快照

- 对 main 的 `backend/app/lesson_problem_mappings.py` 做一次结构化统计：当前登记 11 个课程 ID，均至少有 1 条映射；合计 20 条映射、20 个不同洛谷题号。
- 已映射课程：入门级输入输出、数组、字符串、分支、基本类型、运算符、循环、排序、贪心、二分查找、嵌套循环。
- 当前发布课程统计仍为 95 节（76/18/1）。映射文件覆盖 11 个课程 ID，不能推断其余课程已完成配套练习，也不能把 20 条映射等同于20项已完成人工教学验收。
- 下一步应从课程注册表自动生成完整映射覆盖矩阵，逐条审校题目与知识点、题目难度和练习梯度，避免手工维护统计数字。


### 2026-12-24：课时撤销、FIFO 设计与 P1001 练习映射主线集成

- PR #96 已合并（`3c5b1433571e0c5fd5e0fc20bd65fe8acf3aad8e`）：管理员撤销误记出勤通过追加 reversal 流水恢复余额，保留原始确认审计并支持幂等重试。
- PR #99 已合并（`ab7e3f813771715efe6e83b252b84321ab4d2341`）：建立课时包分配与 FIFO 到期核销设计基线；该合并仅为设计文档，不代表运行时到期核销已启用。
- PR #100 已合并（`72deda9fc4baa691ef680ac19ed3501c1b92a466`）：输入输出课程新增经核验的洛谷 P1001 映射；对应 PR CI run `51529031640` 全部成功。
- 当前课程统计为入门级 76 节、提高级 18 节、NOI 级 1 节，共 95 节；映射目录有 20 条记录、20 个不同题号，覆盖 11 个课程 ID。课程覆盖矩阵、教师审校与课堂试讲仍未完成，详见 `docs/LESSON_COVERAGE_AUDIT.md`。
- 课时模块已有账户、课时包、追加式流水、排课、签到消课及管理员补偿撤销；FIFO 包分配/到期核销、补课关联、机构规则配置和统计导出仍未实现。
- 正式 C++17 判题仍保持 fail closed：没有独立生产 Runner HTTP 服务及经对抗验收的沙箱监督器，不得在 API 或普通 worker 主机执行学生代码。
- 下一切片优先实现课时包分配与 FIFO 核销的安全迁移和事务服务；并行推进独立 Runner 部署设计与验证。CI 成功不替代用户 Windows 本机部署验收。


### 2026-12-24：生产 Runner trust-zone 与验收契约合并（PR #103）

- PR #103 已 squash 合并至 main，merge commit `223fcefa16e4d98dd7dc0fd082b0cc585be58afc`；CI run `51534743901` 的 backend、frontend、container-images 三个 Job 全部 success。
- 更新 `docs/ISOLATED_JUDGE_RUNNER_DESIGN.md` 所定义的信任边界、网络策略、任务/结果 digest 与 lease 绑定、fail-closed 生命周期、资源限制及生产验收证据要求；进度摘要见 `docs/PROGRESS_2026-12-24_RUNNER.md`。
- **仅完成设计/验收契约，不代表生产 Runner 已部署。** 独立 Runner HTTP gateway、隔离执行节点/监督器、密钥轮换运维、主机级网络/资源/逃逸对抗验收及端到端 C++17 评测仍未完成。学生代码继续不得在 API 或普通 worker 执行，正式评测保持 fail closed。
- Issue #102 保持开放，直到真实生产执行设施和安全验收交付。
- Issue #101 已明确课时包逐包余额、不可变 allocation、FIFO、精确反向撤销及历史余额迁移策略；运行时实现尚未完成。历史消课不得猜测回填 package_id。


### 2026-12-24：课时包逐包余额与 FIFO 消课运行时实现合并（PR #104）

- PR #104 已 squash 合并至 main，merge commit `d2ba40f95d2199252b7bcab2bc3d110443dd6f73`；CI run `51537024372` 的 backend、frontend、container-images 三个 Job 全部 success，后端测试、Ruff、Alembic 迁移验证、前端构建及容器健康检查均通过。
- 新增逐包余额与不可变 ledger allocation；出勤消课按最早到期包优先、永不过期包最后的 FIFO 顺序分配，可跨包消费；账户聚合余额与逐包余额不一致时 fail closed。
- 新消费撤销按原 allocation 精确恢复；迁移前历史消费没有包归属时，撤销进入独立 recovery package，不猜测历史归属。迁移保留历史流水，将已核对聚合余额承接到无到期 legacy opening package。
- **本次不开放到期核销 API 或定时任务**；过期余额若未完成核销会触发一致性拒绝，避免错误消课。真实数据迁移仍须备份、余额对账和副本演练。
- 后续：实现默认关闭的到期核销流水/负 allocation、并发与幂等边界测试及迁移演练；继续补课关联和机构级请假/缺勤规则。生产 Runner 仍是正式评测开放的硬门槛。


### 2026-12-24：课时包到期核销运行时实现合并（PR #105）

- PR #105 已 squash 合并至 main，merge commit `0ef88072c7ec45aaccd7c3aa3403ca72e8fbf627`；PR head `251823c93b018be2b55f8f0f75de093a0e71a11d` 对应 CI run `51562619477` 的 backend、frontend、container-images 三个 Job 全部 success。后端测试、Ruff、Alembic 迁移验证、前端格式/类型/生产构建、容器 non-root 与 Compose 健康检查均通过。
- 管理员发放课时包可设置未来时区感知到期时间；新增管理员专用、CSRF 保护且幂等的手动到期核销接口。
- 签到消课前先核对账户聚合余额与逐包余额；对已过期且仍有余额的课时包追加负数 expiry ledger 与不可变负 allocation，并同步归零包余额及账户余额；随后仅从有效课时包按 FIFO 消课。核销事件独立提交，即使后续签到因余额不足失败也不会抹去到期事实。
- 历史流水不修改、不猜测旧消费的包归属；SQLite UTC 时区归一化、幂等重试和核销先于签到等边界已有回归测试。
- **未完成/不得误称**：尚无后台 scheduler、到期通知或无人值守核销 worker；PostgreSQL 并发/负载验证及真实数据备份、对账、副本迁移演练仍待完成。课时管理整体仍缺补课关联、机构级请假/缺勤规则和统计导出。
- 下一步：保持生产评测 fail closed，优先推进独立 Runner gateway/sandbox supervisor 的实现与主机级验收；课时侧补齐可靠定时核销与运行观测，再做真实数据迁移演练。


### 2026-12-25：Runner keyring 合并与 ASGI 适配推进

- PR #107 已 squash 合并至 main，merge commit `3a7ff9b150292c9357c317619b155767fa0fc797`；最新 PR CI run `51747092909` 的 backend、frontend、container-images 全部 success。主线现有有界不可变 keyring（最多 8 个 key）、严格 JSON 配置解析、key-ID 解析及 HMAC/replay verifier 适配层。
- PR #108 已 squash 合并至 main，merge commit `769034573d2321664cdcbc00373d9c410a037eae`；head `d17bc92fc07c4b60efe27dd8648f8a90e2597769` 的 CI run `51747676634` 中 backend、frontend、container-images 全部 success。PR 仅增加 ASGI 层 keyring 认证接入与集成测试，不重复携带 #107 的 keyring 实现。
- #107/#108 均属于认证控制面原语，不构成生产 HTTP 网关。trusted transport/workload identity、生产密钥注入与轮换运维、反向代理预缓冲限制、独立执行节点和 sandbox supervisor、内核级资源/网络隔离、主机级对抗验收仍未交付。
- 学生代码不得在 API 或普通 worker 执行；没有真实隔离 Runner 的端到端 C++17 判题证据前，继续 fail closed，禁止将 queued/compiling/judging 误报为 AC/WA，`ALLOW_PROBLEM_PUBLICATION=false`。


### 2026-12-25：Runner workload identity 与密钥轮换规范

- PR #109 已 squash 合并，merge commit `f8acfe30a8c0b8dcc1b36b02309e4088a5210062`；PR head `415d1c7fff7d0cef5d8047e0c5dbd5047368621b` 的 CI run `51748174483` backend、frontend、container-images 全部 success。
- 设计文档新增 mTLS 客户端证书 URI SAN 到可信 Runner identity 映射、环境隔离、拒绝请求自报身份、代理信任边界、文件型密钥注入、keyring 原子轮换/重叠期/撤销、审计及集成验收要求。
- 本次为生产部署契约与验收规范，不表示 mTLS、密钥管理器、网关或执行沙箱已经部署。学生代码仍不得在 API/普通 worker 执行，真实判题保持 fail closed。


### 2026-12-25：Runner keyring 文件加载与原子轮换原语

- PR #110 已 squash 合并，merge commit `e247106f1cce636e7b7285692e8cd9aecf492aba`；最新 head `4ebdbb128e2f68dfe6b330ff84febc50deeb7436` 的 CI run `51748718603` backend、frontend、container-images 全部 success。
- 新增 `runner_keyring_file.py`：通过 `O_NOFOLLOW` 打开 keyring 文件，限制 16 KiB，校验普通文件、POSIX group/world 权限、可选 owner UID、UTF-8 和既有 keyring schema；不支持 no-follow 的平台 fail closed。
- 新增线程安全 `RunnerKeyringProvider`：先完整加载/验证，再原子替换不可变 keyring；失败 reload 保留旧快照。测试覆盖符号链接、权限、owner、非法 UTF-8、大小上限、成功轮换和失败回滚。
- 该模块尚未接入生产 gateway，也不提供 secret manager、文件 watcher 或生产密钥运维；学生代码执行继续关闭。


### 2026-12-25：ASGI mTLS peer-certificate 接入契约

- PR #111 已 squash 合并，merge commit `b4bd17d0008a327610e001943b8791e9c155f34a`；head `f1c9e435eb9ce411e23c37222c924ec4363fd53b` 的 CI run `51749160299` backend、frontend、container-images 全部 success。
- 明确 ASGI 服务端必须在握手阶段校验客户端证书，并通过标准 TLS scope extension 提供 peer certificate chain；应用层只允许从证书 URI SAN/批准的指纹映射身份，禁止从 header/body/query/IP 推断身份。
- 明确 Uvicorn 虽有 mTLS 握手配置说明，但目前文档未证明它会将 peer cert 暴露到 ASGI TLS extension；不能仅凭能启用 mTLS 就认定满足网关身份提取需求。
- 本 PR 是部署兼容性/验收契约，不代表已选择或认证生产 ASGI server，更不代表生产网关和沙箱已部署。真实学生代码执行仍保持关闭。


### 2026-12-25：Runner mTLS 身份解析与 TLS 绑定认证入口

- PR #112 已 squash 合并，merge commit `444f18905ce137ae16661a87f82802507a54b0c3`；最终 head `b577f6f4bf942ec51b54b91244d039ba6610fe14` 的 CI run `51751375397` backend、frontend、container-images 全部 success（backend 648 tests passed）。
- 新增 `runner_tls_identity.py`：仅从 ASGI TLS extension 的 peer certificate chain 读取叶证书，限制 ASCII PEM 最大 64 KiB，计算 SHA-256 指纹并匹配不可变 1–128 项 allowlist；缺失 TLS extension/证书、错误 PEM、超限或未知指纹均 fail closed。
- 新增 TLS 绑定 HTTP 认证入口：先从 TLS peer 证书解析可信 identity，再验证 HMAC、原始请求体和 replay nonce；伪造 identity header 不参与身份判定。
- HMAC verifier 的 Runner identity 校验扩展为最长 128 字符的受限 URI 形式，以支持 SPIFFE 风格 workload identity。
- 边界：TLS server 必须先在握手阶段验证证书链、有效期和吊销状态；该代码不执行 PKI 验证、不选定/认证 ASGI server、不创建生产 TLS listener 或 sandbox。学生代码执行继续关闭。


### 2026-12-25：ASGI mTLS server candidate review merged

- PR #113 merged as `be8060d53c498c43e66a448d6f608fdca9e3ed6b`; final head `27e32abe70a2cd068fcfc63e816137db9d971230`; PR CI run `51752413737`: backend, frontend and container-images all passed.
- Documented h2corn as an **unapproved candidate only**, not a production dependency. The repo runtime is Python 3.12, compatible with its published Python 3.11+ floor, but PyPI currently lists release 7.0.0 uploaded 2026-12-17 and one maintainer; pinning, source/artifact review and real socket tests remain mandatory.
- Identified direct-TLS limitation: h2corn documents no CRL/OCSP. The existing leaf fingerprint allowlist can revoke application authorization before body read/replay claim, but this is not TLS-handshake revocation; CA-valid removed certificates can still complete the handshake and must be rejected by the app.
- No server dependency or deployment changed. Ordinary API remains on Uvicorn; no Runner listener is exposed; student-code execution remains disabled.


### 2026-12-25：课时包发放 allocation 守恒修复

- PR #114 squash merged as `50ea67266473db64ce160c752919533634adea6e`; final head `87a6f2a9dfae273ff1743a2ac092acb2c1b48299`; CI run `51753052167`: backend, frontend and container-images all passed.
- 修复课时包发放路径遗漏正向 allocation 的问题：新 grant 现在与 package balance、聚合 ledger 在同一事务内写入等额正向 allocation，明确绑定发放包。
- 测试验证首笔和后续发放均有正确 package ID 与分钟数；幂等重放不会重复分配。历史流水不回填、不伪造来源。
- 这修复了新发放账本的逐包审计守恒；课时管理仍需继续完成真实 PostgreSQL 并发测试、历史对账/人工迁移流程和定时到期任务等剩余验收。


### 2026-12-25：历史课时包 grant allocation 回填迁移

- PR #115 squash merged as `5e69a9041ed6f0a757daed42bb42f11c090dfc32`; final head `b5a52af628b177e137e9c180f4f43653654377ff`; CI run `51753594604`: backend, frontend and container-images all passed, including PostgreSQL `alembic upgrade head`.
- Alembic 0019 为旧版正向 `purchase_record/gift/adjustment` grant ledger 补齐等额正向 package allocation。只使用原始 ledger 已有且同账户的 `package_id`，不推断历史消费/撤销来源。
- 迁移遇到缺失 package 或跨账户引用时 fail closed；已有 allocation 跳过；追加式历史分配不会在该数据修复 downgrade 中被删除。
- 仍需在真实教学数据副本上做逐账户对账和迁移演练；CI 的空库全量迁移通过不等于生产数据迁移已验收。


### 2026-12-25：课时 ledger / allocation 数据库级守恒约束（PR pending）

- 新增 Alembic 0020：所有新插入课时 ledger 在事务提交时必须有 allocation；allocation 总分钟数必须等于 ledger.delta_units，且每个 allocation 的 package 必须属于 ledger.account。
- 使用 PostgreSQL deferred constraint triggers，支持同一事务内跨多个课时包分配；旧 ledger 不被回溯触发。
- 新增 PostgreSQL 集成测试：合法跨包分配通过；漏 allocation、分配总额不符、跨账户 package 均被拒绝。
- CI 改为先执行 `alembic upgrade head` 再跑后端测试，使数据库触发器可在真实 PostgreSQL 服务上被验证。


### 2026-12-25：课时 allocation PostgreSQL 数据库级约束合并

- PR #116 squash merged as `d94119187ed8bb11e55c86f63929fc7fd617aa2a`; final head `2dc934094bae0dd92b06c51b9820d1aaadf2e38b`; CI run `51754777811`: backend, frontend and container-images all passed.
- Alembic 0020 adds deferred PostgreSQL constraint triggers: every newly inserted lesson-hour ledger must have at least one allocation; allocation deltas must sum exactly to ledger.delta_units; every allocation package must belong to the same account.
- PostgreSQL tests validate valid multi-package allocation, missing allocation rejection, mismatched allocation total rejection and cross-account package rejection. CI now runs Alembic upgrade before backend tests, so these cases exercise the actual PostgreSQL triggers.
- Existing historical ledger rows are not retroactively checked or modified. Real production-data reconciliation and concurrency/load rehearsal remain outstanding.


### 开发推进流程优化（2026-12-25）
- 采用“一切片一验证一记录”：每个功能切片完成后立即同步进度文档，不再重复盘点相同代码或反复轮询同一 CI。
- CI 等待期间推进不依赖该结果的工作；只在失败时读取失败 job 日志，合并前集中确认必要门槛，并用 expected head SHA 防止竞态。
- 安全门槛不因提速而降低：生产数据迁移先只读审计/副本演练；未完成独立隔离 Runner 验收前，不执行学生代码、不开放正式判题。
- PR #116 已通过 PostgreSQL 真实触发器集成测试；下一步聚焦课时并发/原子性验证和生产数据只读对账，不重复检查已完成的 FIFO 实现。


### 2026-12-26：出勤冲正原因长度边界测试

- 后端测试覆盖出勤冲正原因最小/最大长度边界（2 字符、501 字符均应被请求校验拒绝），并确认拒绝时不产生流水。
- 该切片仅增加验证覆盖，不改变业务行为；CI 验证待完成。


### 2026-12-26：出勤冲正重放保留原始审计信息

- 在既有成功冲正与重复请求测试中增加断言：重复请求携带不同原因时，系统仍保留首次冲正流水的原始 reason 与 attendance 级幂等键。
- 验证重点是审计不可被重放请求覆盖；不改变冲正业务行为或账务金额。
- 变更基于 PR #141 的原因边界测试分支继续扩展；尚未本地运行，CI 待验证。


### 2026-12-26：历史出勤冲正恢复课时包测试

- 新增回归测试模拟旧版消课流水缺少 package allocation、无法可靠追溯原始课时包的场景。
- 验证管理员冲正创建明确标记的 `reversal_recovery` 非到期恢复包，恢复分钟数进入该包而不伪造原始包来源；原始包余额保持已消课状态，账户汇总余额守恒。
- 该测试覆盖历史数据兼容分支，不代表真实生产历史数据已完成对账或迁移演练；尚未本地执行，CI 待验证。

- 补充历史恢复路径的重复请求断言：重复冲正返回 replayed，不会重复创建恢复包或第二条 reversal ledger，账户余额保持不变。


### 2026-12-26：课时到期核销外部调度 worker 实现（待 CI）
- 新增单次批处理模块 `backend/app/lesson_hour_expiry_worker.py`，供外部 cron/Kubernetes CronJob 周期调用；不将调度器耦合进 API 进程。
- worker 只发现已到期且仍有余额的账户，随后逐账户使用 PostgreSQL 行锁（`SKIP LOCKED`）并在独立事务中复用现有追加式核销服务；单账户失败回滚并继续其他账户，最终以非零退出码反馈调度平台。
- 强制 PostgreSQL 方可运行；必须配置有效的启用管理员 UUID 作为审计 actor，拒绝缺失/无效/非管理员 actor。
- 新增 worker 回归测试，覆盖一次性核销、包余额与账户余额守恒、allocation 来源/金额、重复运行幂等及非管理员 actor 拒绝。
- 本次尚未本地运行，CI 待验证；未自动部署 cron，也未完成生产调度告警、到期通知或 PostgreSQL 多实例压力验收。

- 补充账户级故障隔离测试：模拟一个账户核销失败，确认失败账户不变更、其他账户继续成功，worker 返回失败计数供调度层告警。

- 运行手册见 `docs/LESSON_HOUR_EXPIRY_WORKER_OPERATIONS.md`，涵盖 PostgreSQL 前置条件、外部调度、退出码告警、最小权限和账务回退边界。

- 到期 worker 故障日志增加账户 UUID 与异常类型，避免打印异常消息或学生个人信息；新增测试验证故障定位字段存在且异常消息不泄露。

- PR #144 首轮 CI 发现 worker 的 `Callable` 导入位置不符合 Ruff UP035；已改为 `collections.abc.Callable`，等待重新运行 backend lint/tests。

- PR #144 第二轮 CI 暴露两处历史课时测试格式不符合 Ruff formatter；已按 formatter 输出修正 `test_lesson_hour_expiry_worker.py` 与 `test_lesson_hour_routes.py`，等待重新验证。

- PR #144 第二次 Ruff formatter 检查进一步指出两处断言应合并 `select(...).where(...)` 行；已按实际 formatter diff 修正，等待第三轮 backend CI。

- PR #144 第三轮后端测试发现账户故障隔离测试夹具中的学生用户名超出规范长度；已缩短用户名，修正后待重新运行 657 项后端测试。

### 课次排课冲突校验补强（待 CI）
- 创建课次时除教师时间冲突外，增加对班级当前所有学员的时间冲突检查，覆盖同一学员同时加入不同教师班级的情况。
- 事务内先锁定教师，再按 UUID 稳定顺序锁定当前学员行；不同教师同时为同一学员排课时，后获得学员锁的事务会在锁后重新查询并发现前一事务已创建的重叠课次。
- 新增回归测试：不同教师的两个班级共享一名学员，重叠课次返回 409；首课结束时间与次课开始时间相邻时允许排课。测试尚未本地执行，CI 待验证。
- 继续补齐班级成员变更一致性：新增学员时与排课使用相同课堂行锁，并锁定学员行；若该班已有未来课次，检查该学员在其他有效班级是否存在重叠课次，冲突则拒绝加入。加入成功后为目标班级所有尚未开始的排定课次补建缺失的 pending 出勤记录，避免学员加入后漏掉已排课次。新增成功补建出勤和跨班级冲突拒绝测试，CI 待验证。
- 排课冲突查询收紧为仅检查 `scheduled` 课次，已完成/已取消课次不阻挡后续排课；设计文档同步明确该边界。
- 增加 PostgreSQL 双线程并发排课专项测试：两个不同教师同时为共享学员创建重叠课次，预期一个成功、另一个在获得学员锁后检测冲突并返回 409；SQLite 环境显式 skip。
- 学员冲突检测改为基于有效班级成员关系关联课次，而非依赖签到快照；因此可识别历史课次缺少 attendance row 的数据，不会因旧数据漏建签到记录而漏掉重叠冲突。回归测试显式删除一条历史签到快照后验证仍返回 409。
- 冲突查询增加 `Classroom.status == active` 条件；归档班级遗留的 scheduled 课次不再阻挡新有效班级排课。新增归档班级历史课次不阻挡当前有效班级排课的测试。
- 补充重新入班幂等测试：重新激活成员关系时保留已有签到快照，不重复创建同一课次的 attendance row。

- PostgreSQL 专项测试的 UUID 后缀用户名已缩短至规范长度，避免账号规范校验导致并发锁测试在 CI 初始化数据阶段失败。

- PR #143 已合并 PR #144 的 worker 实现并同步 main；PR #145 分支已同步合并后的 expiry worker 基线，保留跨班级排课保护变更。

- PR #143 已合并 main（含课时到期核销 worker）；PR #145 已改为直接基于 main，验证跨班级排课和成员课次同步的完整测试集。

- PR #145 首轮 CI 的 Ruff 检查发现新增测试中一处未使用模型导入、一个无用 package_id 变量和一个未使用 admin 解包变量；均已清理，并按 Ruff import sorting 拆分数据库导入。

- PR #145 第二轮 Ruff lint 已通过，formatter 指出四处链式查询/断言换行不符合 Black 风格；已按 Actions diff 修正，等待再次验证。


### 2026-12-26：PR #145 CI 定向修复
- 最新失败 run `51885975926` 的 frontend、container-images 均通过；backend 仅在 Ruff formatter 阶段失败，定位为新增入班冲突测试中两处断言布局。
- 已依据 Actions formatter diff 修正 `backend/tests/test_classroom_routes.py`，只调整格式，不改变断言语义；新 head 的 backend 测试、迁移和并发测试仍需 CI 验证。


### 2026-12-26：签到列表批量查询优化同步
- 将 PR #146 的批量签到查询与 PR #145 最新跨班级排课保护组合，保留成员行锁、冲突检测及所有回归测试；新增固定查询数测试。同步后由 CI 验证组合结果。


### 2026-12-26：PR #146 CI 定向修复
- frontend 已通过；backend Ruff lint 指出新增查询计数测试在 finally 中使用宽泛 `except Exception: pass`。已改为使用 SQLAlchemy `event.contains` 判断监听器是否注册，再精确移除，避免吞掉清理错误。
- 本轮未改变业务逻辑或测试断言；新 head CI 待验证。

### 2026-12-26：PR #146 第二轮 CI 定向格式修复
- Ruff lint 已通过；formatter 指出批量签到分组字典初始化应为单行。已按 formatter diff 调整 `backend/app/lesson_hour_routes.py`，仅格式变更。前端与容器镜像检查已通过；等待新 head backend 全量测试。

### 2026-12-26：课次取消审计与消课保护（PR #147 已合并）
- 新增课次取消元数据：原因、操作者、时间；Alembic 0021 为历史课次保留 nullable 字段，不猜测旧记录的取消原因。
- 新增教师/管理员取消 scheduled 课次接口：原因必填；pending 出勤同步标记 cancelled；重复请求幂等且保留首次审计信息。
- 存在未冲正消课时拒绝取消，要求管理员先使用追加式冲正接口，取消接口不直接更改余额/账本。
- 签到确认和取消都锁定课次行，避免并发签到与取消互相穿透。
- 新增测试覆盖成功取消、出勤同步、审计字段、幂等重放、已消课未冲正拒绝及原因长度校验。PR #147 CI run `51892250550` 的 backend、frontend、container-images 全部通过；已 squash 合并为 `7ebfaaf`。
- 未硬编码请假/缺勤收费规则；仍需机构确认通知时限、扣课规则和补课期限后再配置实现。

- PR #147 首轮 backend Ruff 检查仅发现 Alembic migration 与测试文件的 import 排序问题；已按 Ruff import-sort 输出修正，未改变业务逻辑。前端已通过，容器镜像和新 head backend 待重新验证。

- PR #147 第二轮 backend Ruff lint 已通过，formatter 仅要求将课次锁定的 select 链压为一行；已按 CI 输出修正。前端已通过；后续 backend 迁移与测试、容器镜像检查待新 head 验证。

### 2026-12-26：比赛进行中排行榜自动刷新（PR #148 已合并）
- 比赛详情页在比赛处于 running 且当前用户为参赛者或比赛管理者时，每 15 秒仅请求一次排行榜接口；不重复拉取题面、名单等无关数据。
- 刷新请求使用单飞保护避免慢请求重叠；短暂网络错误保留最后一次成功的排行榜快照。
- 比赛结束/离开页面/失去参赛或管理权限时清理定时器；学生代码仍只保存排队，不将排队状态当作真实评测结果。
- PR #148 CI run `51892773308` 的 backend、frontend、container-images 全部通过；已 squash 合并为 `804a234`。
- PR #146 已合并 main（`f066791`），重复优化 PR #128 已关闭并标记为 superseded。
- PR #147 课次取消审计与账务保护已通过 backend/frontend/container-images CI run `51892250550` 并合入 main（`7ebfaaf`）。

### 2026-12-26：比赛开始前允许学员退出报名（PR #149 已合并）
- 新增学生专用退出报名接口：仅允许当前状态为 scheduled 的比赛；锁定比赛与参赛记录后将状态置为 withdrawn，开始时刻后返回 409。
- 退出后无法查看私有比赛排行榜；按现有规则可在比赛开始前重新报名，重新报名时间刷新。
- 比赛详情页增加“退出报名”入口，只对已报名学生且比赛尚未开始时显示；使用 CSRF 保护并在成功后刷新报名状态。
- 新增测试覆盖退出、排行榜权限收回、重新报名，以及比赛开始后拒绝退出。PR #149 CI run `51893963390` 的 backend、frontend、container-images 全部通过，已 squash 合并为 `be48ac6`。

- PR #149 首轮 backend Ruff lint 已通过，formatter 仅要求将开赛后退出的 409 响应展开为多行；已按 CI diff 修正，后续迁移、测试与容器镜像检查待新 head 验证。

- 发现私有比赛受邀学员退出后会因名单接口不再返回 withdrawn 参赛者而导致页面重载误报“比赛不存在”；已移除成功退出后的整页数据重载，改为本地更新报名/排行榜状态，保留当前比赛上下文。

- 补强开赛后退出测试的时区夹具：兼容 SQLite 读回无 tzinfo 的时间戳，测试时显式恢复 UTC，避免把测试环境的 naive datetime 误当业务行为。

- 排行榜自动刷新遇到权限撤销（服务端 404 Contest not found）时，清空旧排行榜并撤销本地 registered 状态；仅对暂时性网络/服务错误保留上次成功快照，避免已退出/被取消资格的学生继续看到过期成绩。

- PR #149 第二轮 backend Ruff lint 已通过；formatter 仅要求将开赛时间测试中的条件表达式整体括号化，已按 formatter diff 修正。

### 2026-12-26：课次取消前端入口与学生通知（PR 待验证）
- 教师/管理员在课时管理页的 scheduled 课次卡片中可填写取消原因并发起取消；取消后刷新课次列表并展示已取消状态及原因。
- 学生课表也显示取消状态和取消原因；教师课次列表与学生课表 API 增加 cancellation_reason/cancelled_at 字段。
- 前端不直接改账本；若课次已有未冲正消课，后端 409 会作为错误提示返回，必须先由管理员走既有冲正流程。
- 新增 API 回归断言，确保取消原因在教师课次列表和学生课表中均可见。CI 待验证。

- PR #150 首轮 backend Ruff lint 已通过；formatter 仅要求将教师课次列表 GET 测试调用压为单行，已按 CI diff 修正。

- 管理员在已消课出勤行可填写原因并执行追加式冲正；成功后刷新课次和当前选中学员余额。教师无冲正入口。教师列表的 consumed 状态已排除已冲正记录，并单独返回 reversed 标记。

- PR #150 第二轮 backend Ruff lint 通过；formatter 仅要求将管理员冲正后的教师课次列表 GET 测试调用压为单行，已按 CI 输出修正。

- 课次取消操作增加二次确认提示，明确说明待确认出勤会标记取消且已消课流水不会自动退款，降低误操作风险。

- 管理员执行出勤冲正前增加二次确认，明确告知系统追加反向课时流水且不会删除原始记录，降低误冲正风险。

- 学员个人课表进一步区分有效扣课与已冲正状态，避免冲正后仍显示“已扣课”。


### 2026-12-29：课时取消与冲正教学界面合入主干（PR #150）
- PR #150 已通过最新 GitHub Actions CI：backend（Ruff、PostgreSQL migrations、backend tests）、frontend（依赖审计、格式/类型检查、生产构建）、container-images（Compose 配置、镜像构建、non-root、健康检查）全部 success。
- 已按预先授权 squash 合并到 main，提交：d122353642826c719816da3a346de6bed05e00d6。
- 教师/管理员可在课时管理页面取消尚未开始的课次并填写原因；学生与教师课表展示取消状态和原因。
- 管理员可在教学界面发起出勤冲正；教师无此权限。成功后刷新课次和学员余额；未冲正消课仍由服务端拒绝取消，界面不直接改余额或账本。
- 展示学生课表中的冲正状态，避免已冲正消课仍显示为有效扣减。
- 本次 CI 是 GitHub 托管环境验证，不等于用户 Windows 教学机验收或生产 PostgreSQL 数据演练。

### 三天冲刺计划边界（2026-12-29）
- 目标定义为“受控教学试用候选版”，而不是完整正式生产版。
- 第 1 天：主干冻结与核心流程验收清单；检查管理员/教师/学生登录、班级成员、课程、作业、提交入队、课时账户/排课/签到/取消/冲正、比赛报名和排行榜；修复阻断级问题。
- 第 2 天：部署与运维验收准备；完成干净环境启动、数据库迁移、管理员初始化、备份恢复演练说明、配置检查、关键权限与账务回归；Runner 继续保持关闭。
- 第 3 天：用户本机 Windows/WSL 环境冒烟和教师/学生测试账号流程验收，整理已知限制、回滚步骤与试用手册，形成可受控试用候选版本。
- 明确不承诺三天内完成生产级隔离 Runner、恶意代码对抗测试、真实教学数据迁移对账、并发/压力验收及公网生产部署；这些属于正式开放代码执行的独立安全门槛。


### 2026-12-29：建立受控教学试用冲刺清单
- 新增 docs/MVP_RELEASE_CHECKLIST.md，将发布拆成“先交付受控教学试用版”和“Runner 安全验收后开放真实在线评测”两阶段，避免因完整生产 Runner 尚未完成而无限期推迟学校开始使用。
- 清单明确 P0/P1 阻断发布、P2 可在告知限制后进入受控试用、P3 后续优化；列出三天冲刺验收顺序、课时账务校验、备份恢复、Windows/WSL 部署和教师/学生端到端流程。
- 明确请假/缺勤/补课等商业规则未获学校确认前不得自动扣课时；真实 C++17 执行仍须独立隔离 Runner，队列状态不得伪装成评测结果。
- 这是发布范围和验收流程的收敛，不代表学校本机部署或真实教学验收已经完成。


### 2026-12-29：教学试用部署文档校准
- 更新 `docs/TEACHING_PILOT_RUNBOOK.md`：删除过期的历史 HEAD/CI 编号与旧测试数量，要求部署前核对当前 main 完整 SHA 及该提交对应的 CI；补充课时账户、课次签到/取消/管理员冲正和比赛退赛的测试账号演练步骤。
- 明确提交只能验证持久化记录及“待评测/排队中”状态，不能视为真实 C++17 编译执行或 AC/WA。
- 更新 `docs/AUTHENTICATION.md`：将早期“认证和前端仍待完成”的过时描述改为当前内部账号模式及真实试用边界；保留 Origin/CSRF、HTTPS Cookie、密钥保护和 Runner 未验收前不开放代码执行的要求。
- 文档提交：runbook `f34ce7f7fe5ee7996dc05b08f83d3e7ef2abf44e`；认证文档 `cc385652b6c382296ab59a30354eaf86eebcea73`。
- 验证范围：完成文档内容定向更新；未运行应用测试（无应用代码变更）。需以最新 main 对应 GitHub Actions 结果作为部署代码门槛，学校 Windows/WSL 实机验收仍未完成。
- 下一项：检查部署配置与环境变量默认值是否与试用手册一致，补齐安全启动前检查与备份/恢复操作步骤。


### 2026-12-29：Compose 数据库密码 fail-closed
- `compose.yaml` 不再在缺少 `POSTGRES_PASSWORD` 时静默使用 `local_dev_only`；PostgreSQL 容器密码和 API 数据库连接串都要求显式提供 `.env` 中的 `POSTGRES_PASSWORD`。
- 变更提交：`9f0f99891b619578364d7879414f15097b75584b`。
- 目的：避免遗漏环境文件或变量时以已知弱口令启动教学数据库。已有 `.env.example` 明确要求替换为本机强密码。
- 本轮未在本地执行 Docker Compose 配置验证；等待该提交对应的 container-images CI 检查。学校环境仍须按试用手册完成实际启动验收。


### 2026-12-29：Compose 密码门禁 CI 适配
- 对提交 `9f0f99891b619578364d7879414f15097b75584b` 的 container-images Job 读取日志，确认失败原因是 CI 的 Compose 命令未注入测试用 `POSTGRES_PASSWORD`；并非 Compose 语法或业务代码问题。
- 更新 `.github/workflows/ci.yml`：所有 Compose 检查/构建/启动/清理命令注入专用的非生产测试数据库密码；新增负向断言，验证缺少 `POSTGRES_PASSWORD` 时 `docker compose config` 必须失败。
- CI 修复提交：`8f85a7b58423e102814ae480600a5d6e72aeebc9`。截至记录时尚未检索到该提交对应的 push workflow run，不能宣称验证通过。
- 下一项：等待/核验新 CI；随后补齐备份恢复操作手册，覆盖数据库和私有题目测试包卷。


### 2026-12-29：教学试用备份/恢复操作补充
- 在 `docs/TEACHING_PILOT_RUNBOOK.md` 增加 PostgreSQL custom-format 备份、Compose 题目测试包卷导出、SHA256 校验、隔离测试环境恢复核对及敏感数据保管要求。
- 修正 PowerShell 命令中的 shell 引号与容器内临时备份文件路径；数据库备份先在容器内生成，再通过 `docker compose cp` 复制到主机，避免 Windows PowerShell 二进制重定向损坏备份文件。
- 文档提交：初始补充 `1a371f4`，命令修正 `e08707b`、`e620e1d`。尚未在 Windows/Docker Desktop 实机执行，不能视为已完成恢复演练；只有隔离测试环境恢复成功并抽查课时流水、学员、比赛及题目文件后才算通过。
- CI：修复后的 CI run `52440465467` 仍在运行；frontend 已 success，backend 与 container-images 仍进行中。


### 2026-12-29：Compose 密码 fail-closed 与试用手册更新 CI 验证完成
- 最新完整 CI run `52440675170`（commit `c486c0190627095e150d1aa2adc75535ae1ea72f`）：backend、frontend、container-images 三个 Job 全部 success。
- Backend：`669 passed, 1 warning`；数据库迁移验证通过。Frontend：格式/类型检查及生产构建通过。Container-images：Compose 缺少密码负向断言、默认/worker profile 配置、镜像构建、non-root 检查和容器健康检查通过。
- 因此确认 `POSTGRES_PASSWORD` 缺失时 Compose 拒绝配置，提供 CI 专用密码时默认服务栈和可选 worker profile 配置均有效。
- 这是 GitHub 托管 CI 验证，不代表 Windows/Docker Desktop 本机启动、备份恢复实操或学校真实教学验收已完成；这些仍列为试用前人工门槛。


### 2026-12-29：环境模板移除可复制的弱数据库密码
- 检查 Compose 与 .env.example 后发现：虽然 Compose 已在缺少密码时 fail closed，但环境模板仍预填公开的 change_this_local_password，容易被直接复制后误当作可用强密码。
- 将 .env.example 的 POSTGRES_PASSWORD 改为空值，并将仅供 Compose 外运行后端使用的 DATABASE_URL 改为空值；首次启动必须由操作者主动生成并填写随机数据库密码，避免复制模板就启动已知口令。
- 变更提交：ea2f1b28467c78406602cb054d6bbf3ec8ea0b17，分支：fix/secure-env-example-placeholders。
- 定向检查：Compose 的必填插值使用 :?，空值同样会被拒绝；部署手册已要求生成十六进制随机密码并填入 .env。此次只修改环境模板，等待 PR CI 对 Compose 启动门禁进行验证。
- 同时确认最新部署文档提交对应 CI run 52441106872 的 backend、frontend、container-images 全部 success；backend 迁移与测试、前端构建、Compose 缺密码拒绝/镜像构建/non-root/健康检查均通过。
- 未完成事项仍是学校 Windows/WSL 实机部署、备份恢复演练及教师/学生端到端验收；本次代码与 CI 结果不替代这些现场验收。


### 2026-12-29：环境模板弱密码清理合并
- PR #151 已 squash 合并到 main，合并提交：49a0546f91e7015a2aff1f075996b229831cc156。
- PR CI run 52443520533 的 backend、frontend、container-images 三个 Job 全部 success；覆盖后端测试/迁移、前端格式类型与生产构建、Compose 缺少数据库密码拒绝、默认与可选 worker 配置、镜像构建、non-root 与容器健康检查。
- .env.example 不再提供可复制的数据库弱口令；部署人员必须先生成随机 POSTGRES_PASSWORD。Compose 外运行后端时才需另行填写匹配的 DATABASE_URL。
- 本次完成代码与 CI 门禁；Windows/WSL 实机部署、隔离环境备份恢复和教师/学生端到端验收仍未完成。
- 下一项：继续压缩部署前人工步骤，核对首次启动/管理员初始化/健康检查指令能否组成清晰的单一路径；只修复发现的实际阻断，不重复审查已通过模块。


### 2026-12-29：教学试用手册标题与时间表述校准
- 将 runbook 标题由“明日教学试用”改为可长期复用的“教学试用操作手册（Windows 本机安全试用）”，同步修正 README 文档入口；将“明天需要”“明天上课”改为不依赖日期的通用表述。
- 变更仅涉及文档可读性，不改变部署命令、环境变量或安全边界；未重复运行应用测试。
- 下一步：等待文档 PR 检查后合并，继续聚焦可控教学试用交付和现场验收准备。


### 2026-12-29：Windows 教学试用一键启动脚本合入主干（PR #153）
- PR #153 已 squash 合并到 `main`，合并提交：`209407c09dcfdfb2320b7fe39f3ed11849966e04`。
- 对应 CI run `52477215017` 的 backend、frontend、container-images 三个 Job 全部 success；包含后端风格/迁移/测试、前端依赖审计/格式类型/生产构建、Compose 密码缺失拒绝、worker profile、镜像构建、non-root 与全栈健康检查。
- 新增 `scripts/Start-TeachingPilot.ps1`：检查 Docker/Compose，首次创建安全随机密钥，保留已有配置，构建启动服务、执行 Alembic 迁移并等待 API/前端健康；发现已有数据库卷但缺少原环境配置时停止，避免误连或覆盖现有数据。
- README 与 Windows 教学试用手册已改为一键脚本优先，并保留手动启动后备路径。脚本不会删除数据卷、自动创建管理员、开放题目发布或启用真实 C++ 执行。
- 限制：CI 未执行 Windows PowerShell 实机脚本；学校 Windows/Docker Desktop 启动、管理员初始化、教师/学生冒烟及备份恢复演练仍需现场验收。
- 下一步：进入受控教学试用核心流程验收，只修复真实阻断项；保持 Runner 与题目发布安全门禁关闭。


### 2026-12-29：修复 Windows 启动脚本并增加 PowerShell CI 门禁（PR #154）
- PR #154 已 squash 合并到 `main`，合并提交：`a3810b11fe8e6e0efebddd71f96b9f6b1471153e`。
- 修复 PR #153 启动脚本中发现的重复/不完整内容，恢复为单一完整 PowerShell 启动流程；保留已有数据库凭据保护，安全生成缺失随机密钥，不打印密钥，不删除数据卷。
- CI run `52480338608` 的 backend、frontend、container-images 三个 Job 全部 success；后端 `669 passed, 1 warning`，数据库迁移成功，新增 PowerShell Parser 语法检查成功，前端生产构建成功，Compose/镜像/non-root/健康检查成功。
- 重要纠正：PR #153 原 CI 未解析 PowerShell 脚本，不能证明脚本本身可解析；PR #154 新增语法门禁后通过。仍未在学校 Windows/Docker Desktop 主机实机执行，不能据此宣称真实部署已验收。
- 下一步：准备现场部署冒烟清单；受控教学试用仍需管理员初始化、教师/学生端到端和隔离环境备份恢复验收。真实 C++ Runner 与题目发布继续保持 fail closed。
