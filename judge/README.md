# Judge / Runner

判题服务是独立组件。当前 API 仅创建 Submission 和同事务的 JudgeJob outbox 记录；不会编译或执行任何用户提交的代码，也不会在 API 容器或宿主机 shell 中运行学生程序。

## 当前已实现

- 数据库持久化评测任务 outbox，避免提交记录写入成功但队列消息丢失。
- Worker 使用 `SELECT ... FOR UPDATE SKIP LOCKED` 领取待处理任务。
- 每次领取生成独立 claim token；过期 worker 不能完成已被重新领取的任务。
- 长任务可通过 token 校验的 heartbeat 延长租约，避免仍在运行的任务被误回收。
- 任务支持有限重试、租约超时恢复和最终 system_error 状态。

- `apply_judge_result` validates terminal result metadata and atomically writes the submission outcome, per-test metadata, and completed outbox state under the current claim token; stale workers cannot overwrite a newer lease holder.
- 学生提交详情接口只返回逐测试点的状态、分数、资源用量和经过审核的公开诊断；不返回测试输入、期望输出或隐藏数据文件。
- 提交状态通过条件更新避免多个 worker 重复推进。

## 仍未实现

- 本目录目前不包含可执行 Runner。
- 没有启用真实的学生代码编译或运行。
- Worker 进程入口和可选 Compose profile 已实现，但默认不启动；必须显式配置外部 HTTPS Runner 地址、至少 32 字节共享密钥和独立最小权限数据库角色。
- 收到 SIGTERM/SIGINT 后，Worker 会请求 Runner 取消当前执行，并在仍持有租约时释放任务以便重试；若租约已被其他 Worker 接管，则不会改写其状态。
- 没有随本仓库交付的 Runner 服务或隔离执行节点。
- 没有云对象存储或共享存储适配器；当前仅提供 POSIX 文件系统存储。

## Runner 上线前的强制要求

Worker 负责领取任务与保存结果；Runner 必须位于独立、可销毁的隔离环境，默认禁网、非 root，并限制 CPU、内存、进程数、文件大小和运行时间；隐藏测试数据只读挂载且最小授权；不向 Runner 注入数据库口令或长期密钥。

Docker 容器不是充分的安全边界。正式开放前需要独立主机/虚拟机隔离、安全评审和对抗测试。任何 Runner 故障都不能影响 API、数据库或其他学生的评测任务。

隐藏测试数据与标准输出不得由普通题目 API 读取。对外仅返回允许公开的判题状态、分数和经过审核的诊断信息。

## 可选 Worker 进程

Worker 控制进程与 API 分开运行，不接收来自学生浏览器的请求，也不在本地执行 C++：

1. 按 [Worker 数据库最小权限配置](sql/judge_worker_role.sql) 创建独立 PostgreSQL 登录角色；配置 `.env` 中的 `JUDGE_WORKER_DATABASE_URL`，并确保用户名不同于 API 的 `POSTGRES_USER`。
2. 配置 `RUNNER_BASE_URL`（HTTPS）和独立随机 `RUNNER_SHARED_SECRET`（至少 32 字节）。
3. 只有在外部 Runner 已完成独立沙箱安全评审后，才启动：`docker compose --profile judge-worker up -d judge-worker`。
4. Worker 使用单独的 Compose 网络连接 PostgreSQL 和外部 Runner；不加入 API/Redis/Web 网络；测试包卷以只读方式挂载。
5. 容器启用只读根文件系统、非 root 用户、丢弃 Linux capabilities、禁止提权并限制 CPU、内存和进程数。部署环境仍须用主机防火墙/网络策略将出站流量限制到指定 Runner。
6. 未配置专用数据库角色或 Runner 时，Worker 会拒绝启动；默认 Compose profile 不会启动 Worker。

该 Worker 入口只是调度和控制面，不代表 Runner 已交付。当前仓库仍没有编译器沙箱、Runner 服务端、沙箱监督器或真实 C++ 执行能力。
