# HanboweiOJ 教学试用推进记录（2026-12-29）

## 本批完成

- PR #152 `docs: make teaching pilot runbook reusable` 已 squash 合并到 `main`，合并提交：`ee01d7c0ad7dd09b672d093e3a189ce4598e9aa0`。
- PR #152 对应 CI run `52470796051` 的 backend、frontend、container-images 三个 Job 全部 success。
- 本次 CI 覆盖后端风格检查、数据库迁移和测试；前端依赖审计、格式/类型检查及生产构建；Compose 缺少数据库密码时拒绝配置、可选隔离 worker profile、应用镜像构建、non-root 与容器健康检查。
- Runbook 标题和时间措辞已改为可长期复用的 Windows 本机教学试用说明；README 同步更新入口。

## 当前交付边界

- 受控教学试用仍以用户 Windows/WSL 机器完成实际启动、管理员初始化和教师/学生测试账号冒烟为发布前人工验收门槛。
- 备份与恢复命令已写入手册，但尚未在学校机器及隔离恢复环境实操验证。
- 学生 C++17 代码仍只进入持久化队列，不会真实编译执行；不得将 queued/judging 显示为 AC/WA。
- `ALLOW_PROBLEM_PUBLICATION=false` 保持关闭；真实代码执行必须等待独立隔离 Runner 与安全验收。
- 请假、缺勤、补课等扣课规则未获学校确认前，不启用自动扣减。

## 下一步（按交付阻断优先）

1. 精简并核对首次启动、迁移、管理员初始化和健康检查的唯一操作路径。
2. 用一份清单完成教师/学生核心流程验收，记录具体阻断，不重复审查已通过的 CI 模块。
3. 准备学校 Windows/WSL 实机验收步骤；不将 CI 结果冒充本机验收。
4. 仅在受控试用流程稳定后推进 Runner 隔离执行，保持当前安全门禁。


## 新增完成：PR #153 Windows 一键启动脚本
- PR #153 已 squash 合并到 `main`，合并提交 `209407c09dcfdfb2320b7fe39f3ed11849966e04`。
- CI run `52477215017`：backend、frontend、container-images 全部 success。
- 新增 `scripts/Start-TeachingPilot.ps1`，负责 Docker/Compose 前置检查、安全生成缺失密钥、启动服务、执行数据库迁移、等待 API 与前端健康检查；已有数据库卷但缺失原 `.env` 时 fail closed，避免破坏现有数据连接。
- README 和 runbook 已提供一键启动路径及手动后备路径。脚本不删除数据卷、不自动创建管理员、不开放题目发布或真实 C++ 执行。
- 未完成：Windows/Docker Desktop 实机执行、管理员初始化、教师/学生测试账号流程、隔离环境备份恢复演练。CI 不替代这些验收。
- 下一步聚焦核心教学流程验收和实际阻断修复，避免重复检查已通过模块。


## 新增完成：PR #154 修复 Windows 启动脚本并通过完整 CI
- PR #154 已 squash 合并，提交 `a3810b11fe8e6e0efebddd71f96b9f6b1471153e`。
- 修复此前合入脚本的重复/不完整内容；新增 CI PowerShell Parser 检查，语法检查通过。
- CI run `52480338608`：backend、frontend、container-images 全部 success；后端 `669 passed, 1 warning)，Alembic 迁移、前端生产构建、Compose 镜像构建、non-root 与健康检查通过。
- 此项仍不等于 Windows 实机验收：学校电脑 Docker Desktop 实际启动、管理员创建、教师/学生端到端及备份恢复演练待现场执行。
- 现场启动前提：新安装可由脚本生成本机密钥；已有数据库必须保留原 `.env` 与密码。发现旧数据卷但缺少原配置时脚本应停止，不得清卷或重置密码。
- 安全边界保持：不执行学生 C++17 代码，`ALLOW_PROBLEM_PUBLICATION=false`，课时扣减规则未获学校确认前不启用自动扣减。


## 2026-12-29：课时可用余额与过期退款边界

- PR #157 已合并至 main（`1ff3998a7a65737e3784934fcd24961ca4463985`）。学生余额接口区分可消费余额与待核销过期余额，保留旧聚合字段兼容；只读 GET 不触发账务写入。CI run `52485851674` 三个 Job 全部 success。
- PR #158 新增撤销出勤时的过期包保护：原 allocation 先精确恢复，随后在同一事务中对已过期包追加到期核销，避免撤销后短暂/长期恢复过期可用余额。新增回归测试覆盖流水、账户余额、包余额及 allocation。
- PR #158 当前 head `5792f6b5e6aa199ba5104a8331359457a744eacb`；最新 CI run `52487030098` 处于 pending，尚无 job 结果。不得将前一轮 Ruff 格式失败或修复后的待运行状态误报为通过。
- 后续：等待最新 CI 全绿后合并；继续完成历史课时账户人工对账保护、PostgreSQL并发/生产数据副本演练。生产 Runner、真实 C++17 执行、Windows 实机验收仍未完成。
