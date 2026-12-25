# 课时包到期核销 sweep worker 实施契约

**状态：** 实施前设计与验收契约；当前到期核销仍由业务请求路径触发，尚无后台 scheduler/worker。本文不表示 worker 已部署或自动核销已启用。

## 1. 目标与非目标

目标是在不依赖签到流量的情况下，及时为到期课时包追加 expiry ledger/allocation，并提供可观测、可恢复、可重复执行的后台处理能力。

非目标：
- 不重写或替代签到路径中的同步到期核销；同步核销仍是余额正确性的最终保障。
- 不修改或推断历史 ledger/package allocation。
- 不自动执行任何数据修复；账户与逐包余额不一致时必须隔离并报警。
- 不在 API web worker 启动时隐式创建多个 scheduler 实例。

## 2. 部署边界与开关

- worker 必须是独立进程/容器，不运行在面向公网的 API 请求进程内。
- 默认配置 `LESSON_HOUR_EXPIRY_SWEEP_ENABLED=false`；只有迁移、指标、告警和运维手册齐备后由管理员显式开启。
- worker 使用专用最小权限数据库账号；只允许读取到期包并通过受控账本服务写入 expiry ledger、allocation、package balance 和 account balance。
- 不向 worker 暴露学生代码、判题 Runner 凭据或不相关密钥。
- 停止信号应停止领取新账户，等待当前事务结束；超时后由数据库回滚未提交事务。
- scheduler 仅负责唤醒 worker；任务逻辑必须可由命令行手动触发一次，便于演练与故障恢复。

## 3. 扫描与并发协议

1. 每轮以 UTC 当前时间为唯一 cutoff，限制最大账户批次和单轮执行时长。
2. 先按稳定顺序选出可能存在到期余额的账户 ID；扫描查询必须有索引支持，不允许一次加载全部历史流水。
3. PostgreSQL worker 领取账户时使用行级锁与 `SKIP LOCKED`，不同 worker 可处理不同账户；SQLite 不作为生产 worker 并发后端。
4. 每个账户事务内按统一锁顺序锁定学生行、账户行，再锁定相关 package balance/package 行；与发放、签到、撤销路径遵循同一锁顺序。
5. 重新读取并校验账户聚合余额等于逐包余额合计；不一致时回滚该账户事务、记录隔离事件并继续处理其他账户。
6. 对每个 `expires_at <= cutoff` 且剩余分钟大于零的包，追加唯一幂等 expiry ledger 和等额负 allocation，再同步更新包余额与账户余额。
7. 数据库唯一约束/守恒触发器是最后防线；唯一键冲突时重新读取已存在事件并验证其账户、包、分钟数完全一致，不得吞掉不匹配冲突。
8. 每个账户单独提交。一个账户失败不得回滚其他账户已成功处理的事务；同一账户不得出现部分提交。
9. 扫描结束后记录本轮 cutoff、候选账户数、成功账户数、核销包数/分钟数、冲突数、失败数、耗时和最老待处理到期时间。

## 4. 幂等与业务不变量

- 每个 package 的到期余额只能核销一次；幂等键至少绑定 package ID 与 expiry policy version。
- 账本 delta 必须等于该账本全部 allocation delta 之和；allocation package 必须属于 ledger account。
- account balance 必须等于逐包余额合计，且二者均不得为负数。
- 到期包不能被签到消费；即使 sweep 延迟，签到事务仍须先执行同步到期核销。
- 对已过期包发生历史签到撤销时，按原 allocation 恢复后必须在同一事务中重新核销已到期余额，不能将过期分钟变为可用余额。
- 任务重试、进程重启、两个 worker 同时扫描、恰好到期边界都不得产生重复核销或负余额。

## 5. 可观测性与告警

至少提供以下结构化指标/日志字段：
- `sweep_run_total{result}`、`sweep_duration_seconds`
- `sweep_accounts_scanned_total`、`sweep_accounts_settled_total`
- `sweep_packages_expired_total`、`sweep_minutes_expired_total`
- `sweep_account_reconciliation_failures_total`、`sweep_idempotency_conflicts_total`
- `sweep_oldest_overdue_seconds`、`sweep_last_success_timestamp`
- 账户 ID、包 ID、ledger ID 使用结构化字段；普通日志不得记录学生姓名、手机号等个人信息。
- 账户对账失败、持续无成功轮次、最老逾期时间超过业务阈值、幂等冲突参数不一致均应告警。
- 指标不得把“扫描完成”误报为“所有账户均已核销”；应分别记录部分失败和隔离账户。

## 6. 验收测试矩阵

### 单元/服务测试
- 无到期包、无余额包、多个到期包、同一 cutoff 边界、NULL expiry。
- 一账户多个包只产生对应包的 expiry ledger/allocation。
- 聚合余额与逐包余额不一致时无写入并产生可观测隔离结果。
- 相同幂等键相同参数可安全重放；相同键不同账户/包/分钟数必须失败。
- 某账户失败不影响同轮其他账户成功。

### PostgreSQL 集成测试
- 两个 worker 并发领取同一批候选账户，账户行锁保证不重复核销。
- worker 在提交前崩溃，事务回滚；重启后可完整重试。
- commit 成功但调用方未收到结果，重放不重复核销。
- 领取后发生并发发放/签到/撤销，锁顺序一致且守恒约束持续成立。
- 大批账户扫描受批次上限约束，不持有跨批次长事务。

### 运行验收
- 使用脱敏生产数据副本，先 dry-run 输出只读候选和差异，不写账本。
- 在副本执行小批量核销，抽查账户余额、包余额、ledger、allocation 四方守恒。
- 演练停止、重启、重复运行、数据库短暂不可用、告警触发和回滚。
- 记录数据库负载、扫描耗时、锁等待、最老逾期时间；据此确定调度频率和批次上限。

## 7. 上线顺序

1. 完成独立 worker 命令入口与默认关闭配置。
2. 实现只读 dry-run，并由脱敏副本验证候选扫描准确性。
3. 复用现有到期核销事务服务，增加 PostgreSQL 批量领取与逐账户提交。
4. 完成上述服务、数据库并发、故障恢复和指标测试。
5. 在脱敏副本执行多轮小批量演练并由管理员审阅对账报告。
6. 先以默认关闭部署 worker，再由管理员显式启用；保留快速关闭开关。
7. 持续监控并将异常账户隔离处理，不允许自动修复账本或余额。

**发布阻断项：** 未完成 PostgreSQL 并发/故障恢复测试、dry-run 对账、脱敏副本演练、告警和显式开关前，不得启用后台自动核销。