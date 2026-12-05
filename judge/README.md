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
- 没有正式部署的 worker 进程或隔离执行节点。
- 没有对象存储适配器、隐藏测试文件校验器和题目发布审核工作流。

## Runner 上线前的强制要求

Worker 负责领取任务与保存结果；Runner 必须位于独立、可销毁的隔离环境，默认禁网、非 root，并限制 CPU、内存、进程数、文件大小和运行时间；隐藏测试数据只读挂载且最小授权；不向 Runner 注入数据库口令或长期密钥。

Docker 容器不是充分的安全边界。正式开放前需要独立主机/虚拟机隔离、安全评审和对抗测试。任何 Runner 故障都不能影响 API、数据库或其他学生的评测任务。

隐藏测试数据与标准输出不得由普通题目 API 读取。对外仅返回允许公开的判题状态、分数和经过审核的诊断信息。
