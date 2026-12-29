# 课时包分配与 FIFO 消课实现说明

## 当前实现范围

- `lesson_hour_package_balances` 保存每个课时包当前可用分钟数；一个课时包对应一条余额记录。
- `lesson_hour_ledger_allocations` 记录每笔消课或撤销在具体课时包上的正负分配；分配记录由数据库触发器禁止 UPDATE/DELETE。
- 管理员发放课时包时，同一事务创建课时包、逐包余额、正向总账流水和等额正向 allocation；每一笔新增发放因此都可从总账追溯到具体课时包。
- 确认出勤时，先锁定学员账户，再锁定可用包余额；按最早到期优先、创建时间和 UUID 稳定排序，永不过期包排在最后。一次消课可跨多个包。
- 若逐包余额合计与账户聚合余额不一致，或者可用包余额不足，接口拒绝消课，不写入部分流水。
- 撤销新消课时，读取原始分配并逐包精确恢复，同时为补偿流水写入反向 allocation；重复撤销仍由现有唯一反向流水和幂等逻辑保护。

## 历史数据迁移

旧流水没有逐包消费归属，不能推断历史上消耗了哪个包。迁移不修改任何历史流水：
- 每个旧课时包的初始剩余量设置为 0，避免将已被消费的历史包总额重复计入。
- 每个账户当前已核对的聚合余额迁入一个无到期日 `legacy_opening_balance` 包。
- 迁移前的历史消课撤销没有原始 allocation；其退款进入独立 `reversal_recovery` 包，并保留原始撤销账本记录。不会伪造历史包归属。

迁移上线前仍必须在真实数据副本上备份、核对账户余额总和、演练迁移并验证迁移前后聚合余额守恒。

## 到期能力尚未开放

本切片不提供设置到期日的 API，不运行自动到期核销任务，也不将到期字段视为已完成。若账户仍包含过期包余额，当前消课会 fail closed，避免继续使用已过期课时。后续必须实现追加式 expiry 流水、逐包负 allocation、事务内先核销过期余额、定时补偿任务、并发/幂等和到期边界测试后，才可开放到期功能。


补充回归覆盖：验证最早到期包优先、跨包分配、精确撤销恢复原包，以及仅有过期余额时拒绝消课且不写入账本。


## 到期核销运行时（当前切片）

- 管理员可通过 `POST /api/v1/admin/students/{student_id}/lesson-hour-expiries/settle` 手动触发某学员到期核销；该操作可重复调用，已核销包不会再次产生流水。
- 出勤消课前，在账户锁内先核对全部逐包余额与账户聚合余额，再将到期包余额逐包写入负向 `expiry` ledger 与负 allocation，并将逐包余额置零。到期流水先独立提交，因此即使随后出勤因余额不足被拒绝，到期核销仍然保留。
- 发放接口接受未来的带时区 `expires_at`；重复幂等请求必须连同到期时间完全一致。未到期包仍按 FIFO 参与消课。
- 当前生产环境尚未部署后台定时任务；管理员手动触发和出勤前结算是已存在入口。外部调度 worker 程序已在 PR #144 提供，但仍需运维配置 PostgreSQL 环境、审计 actor、cron/CronJob、运行告警和日志留存；到期通知、时区策略确认和真实 PostgreSQL 并发测试仍待完成。不得宣称无人值守到期处理已在生产启用。


## 2026-12-25：grant allocation 守恒修复

- PR #114（merge `50ea67266473db64ce160c752919533634adea6e`）修复新发放流程遗漏正向 allocation 的问题。
- 新 grant 的 ledger delta 与其 package allocation delta 相等，allocation 指向同一事务新建的 package；重复幂等请求复用原 grant，不重复写入。
- 后端/前端/容器 CI 全部通过（run `51753052167`）。历史流水不变更，不为旧消费补造 allocation。


## 2026-12-25：历史 grant allocation 回填迁移（PR pending）

- Migration `0019_backfill_lesson_hour_grants` 为迁移前已存在的正向 `purchase_record`、`gift`、`adjustment` ledger 补齐 allocation。
- 这些历史 grant ledger 原本就保存了确切的 `package_id`；迁移只按该明确外键写入等额正向 allocation，不推断历史消费来源、不修改 ledger、不重写余额。
- 回填前先检查 grant 的 package 引用存在且属于同一账户；缺失或跨账户关联时迁移整体失败关闭。
- 已有 allocation 的 ledger 跳过，迁移可重复验证；回滚此数据修复不删除追加式 allocation。


- Migration 0019（PR #115，merge `5e69a9041ed6f0a757daed42bb42f11c090dfc32`）已为迁移前可由 ledger.package_id 精确证明来源的正向 grant 补齐 allocation；跨账户/缺失 package 会阻止迁移。CI 的 PostgreSQL 全量 upgrade 通过，但生产数据副本演练仍未完成。


## 2026-12-25：PostgreSQL allocation 守恒约束（PR pending）

- Migration 0020 新增延迟约束触发器：每一笔新写入的课时 ledger 在事务提交时必须至少有一条 allocation，且 allocation 的分钟数总和必须严格等于 ledger.delta_units。
- 每条 allocation 必须指向与 ledger 相同账户下的课时包；跨账户分配、漏分配或金额不守恒均由 PostgreSQL 在提交时拒绝。
- 采用 DEFERRABLE INITIALLY DEFERRED，允许一次消课/撤销跨多个包写入多条 allocation，在事务提交时统一核验；旧历史 ledger 不会被追溯触发或改写。
- 新增 PostgreSQL 集成测试覆盖合法跨包分配、缺少 allocation、allocation 合计不符和跨账户引用。CI 顺序调整为先升级迁移，再执行后端测试。


## 2026-12-26：外部调度式课时到期核销 worker（实现待 CI）

- 新增 `backend/app/lesson_hour_expiry_worker.py`，提供单次批处理入口 `python -m app.lesson_hour_expiry_worker`，可由受控 cron/Kubernetes CronJob 等外部调度器周期触发。
- worker 先只读发现到期且仍有余额的账户，再逐账户开启独立事务并锁定账户行；调用现有追加式到期核销服务，逐账户提交，避免一个账户异常回滚其他账户。
- 使用 PostgreSQL `FOR UPDATE SKIP LOCKED` 支持多个 worker 实例并行；启动时拒绝非 PostgreSQL，避免 SQLite 忽略行锁而被误当成并发安全环境。
- 必须配置 `LESSON_HOUR_EXPIRY_ACTOR_ID` 指向一个启用状态的管理员用户，核销流水保留可追溯操作人；缺失、无效或非管理员身份均拒绝启动。
- 单账户失败会回滚该账户、记录不含个人信息的异常类型并继续处理其他账户；本轮有失败时进程以非零退出，供外部调度器告警/重试。
- 新增测试覆盖到期包只核销一次、有效包余额保留、ledger/allocation金额与包来源一致，以及拒绝非管理员系统操作人。
- **部署边界：** 本提交只提供单次 worker 程序，不自动创建定时任务，不代表生产环境已部署。正式启用前需在 PostgreSQL 部署中配置受保护的数据库凭据和管理员 actor UUID，并由运维平台配置周期调度、退出码告警及运行日志留存；不得在开发 SQLite 环境启用。
- 本切片尚未本地执行；需由 CI 验证。到期通知、SLA/延迟指标、生产 PostgreSQL 多实例并发验收仍未完成。

- 增加账户隔离回归：模拟单个账户核销异常，确认该账户事务回滚、其他账户仍成功处理，worker 汇总失败数并可向调度器返回非零状态。


## 2026-12-29：历史聚合余额人工对账保护（开发中）

- Migration 0018 为无法追溯历史消费包归属的旧账户建立了单独的 legacy opening balance 包；该包代表迁移时的聚合余额，不是历史课时包的真实剩余明细。
- 新增 `legacy_reconciliation_required` 标志：迁移识别出的旧账户默认进入待人工核对状态；新建账户不受影响。学生/教师确认出勤消课前，若账户仍待核对，接口返回 409，不会写入消费流水。
- 管理员通过 `POST /api/v1/admin/students/{student_id}/lesson-hour-reconciliation` 明确提交核对后的余额和原因。服务端锁定账户，要求人工确认余额与当前账户一致，并要求逐包余额合计与账户余额守恒；不一致时 fail closed。
- 每次成功核对写入 append-only `lesson_hour_account_reconciliations` 审计记录，保存管理员、原因、核对余额、当时 ledger 聚合值和 package 聚合值；数据库触发器禁止修改/删除审计记录。
- 学生余额 API 显示 `legacy_reconciliation_required`，提醒管理员处理。系统不会猜测历史消费来自哪个包，也不会把历史账务自动标记为已核对。
- 当前切片仍需 CI 验证；真实教学数据副本对账、财务/纸质记录核验和 PostgreSQL 迁移演练仍是生产启用前的人工验收门槛。