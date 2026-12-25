# 学员课时管理模块设计

> 状态：正式版需求与领域设计基线；本文件不代表功能已经实现。后续实现必须以现有用户、教师、班级、排课/教学数据模型为基础，先完成模型映射与迁移评审，再开发接口和界面。

## 1. 目标与边界

为培训教学提供可审计的课时账户、课时包、排课、签到、消课、补课和统计能力。课时运营数据与课程学习进度分离；学生掌握知识点的进度不能由课时余额推断。

首版不接入在线支付。购买/充值由管理员登记来源和凭证说明；系统只负责课时权益记录与核销，不处理资金收款。

## 2. 核心领域对象

- **学员课时账户**：按学员维持可用课时汇总；余额必须由不可变流水计算或由事务内维护的余额快照校验，禁止直接覆盖余额。
- **课时包**：课时数量、适用课程/班级（可选）、生效与到期时间、来源类型（购买登记/赠送/人工调整/退款回退）、创建人和备注。
- **课时流水**：每条流水记录账户、变动数量（正数增加、负数扣减）、变动前后余额、原因、关联课次/课时包、幂等业务键、操作者、时间及撤销关联。已入账流水不可编辑或删除；纠错必须追加反向流水。
- **课次/排课记录**：学员、教师、班级（可选）、课程主题、开始结束时间、授课方式、状态和创建人。支持单人课与班课；班课应为每名学员形成独立出勤/核销记录。
- **出勤记录**：每个学员每个课次一条，状态包括待确认、已出勤、按规则请假、缺勤、补课安排、已取消；记录确认人和确认时间。
- **消课记录**：关联出勤记录与流水，记录实际扣减数量、规则版本和幂等键。一个出勤记录最多产生一笔有效消课。

## 3. 关键业务规则

1. 课时数量使用统一最小单位（建议以分钟或半课时为单位配置），展示时转换为课时；避免浮点误差。若首期只支持整课时/半课时，数据库仍使用整数最小单位。
2. 只有具备消课权限的教师或管理员确认有效出勤后，才可创建扣减流水；扣减与出勤状态变更必须处于同一数据库事务。
3. 重复签到、重复请求、任务重试不得重复扣课；以唯一约束和幂等业务键双重保护。
4. 请假、缺勤、临时取消、教师取消、补课的扣课规则由机构配置的规则版本决定。不得把“缺勤必扣”或“请假不扣”硬编码为全局规则。
5. 补课必须关联原课次或标注独立原因；原课次与补课课次不得重复扣减同一权益。
6. 余额不足时默认拒绝消课并提示管理员处理；不得自动产生负余额。若未来允许透支，必须作为显式授权策略和独立审计事件。
7. 课时包到期、退款、赠送和人工调整均产生流水；已消耗课时的退款处理由管理员按明确策略登记，不回写历史流水。
8. 所有管理动作执行服务端角色/对象级权限检查，并写入审计日志；教师仅能访问授权班级/学员。
9. 时间统一存储为带时区时间戳；展示使用机构时区。排课冲突检测应覆盖教师和学员。
10. 课时余额与学习进度、作业成绩、比赛成绩分别建模，互不替代。

## 4. 首版功能切片

- 管理员：开立账户、登记课时包、赠送/调整、查看流水、配置消课规则、导出统计。
- 教师：查看授权学员余额、查看课表、创建/查看课次、签到、按规则申请/确认消课、登记补课。
- 学员/监护人视图（权限与产品策略确认后开放）：查看课表、出勤记录、课时余额和流水摘要；不能修改账本。
- 统计：按学员、班级、教师和日期范围汇总新增、消耗、剩余、请假、缺勤与补课。
- 提醒：余额低于阈值、课时包即将到期、排课冲突和待确认签到。

## 5. 数据一致性与安全验收

- 课时流水只追加；余额快照必须能由流水重算并在后台核对。
- 数据库事务保证签到、扣减流水、余额更新原子性。
- 对账户行加锁或使用等价并发控制，防止并发消课导致超扣。
- 对 account_id + idempotency_key 建唯一约束；对 attendance_id 的有效消课建立唯一约束。
- 通过测试覆盖重复签到、并发扣课、余额不足、取消/撤销、补课、过期课时包、跨教师越权、审计记录和流水重算。
- 任何余额调整都要求原因、操作者和审计记录；禁止物理删除账本流水。
- 备份恢复后核对账户余额快照与流水汇总一致。

## 6. API/界面边界（实现阶段细化）

建议按领域服务拆分：账户与课时包、课次与排课、签到与消课、统计与审计。接口统一使用当前认证会话和权限体系，不创建平行身份系统。所有写接口要求 CSRF/Origin 保护，并对重复请求提供幂等语义。

## 7. 交付顺序

1. 对照现有 User、Teacher、Student、Class、Enrollment 与迁移机制，确认外键和对象级权限边界。
2. 建立账户、课时包、流水、课次、出勤和消课模型及 Alembic 迁移。
3. 实现事务化课时服务与幂等约束，先做后端测试。
4. 实现管理员/教师界面和统计；学员只读视图随后开放。
5. 完成权限、并发、重试、备份恢复和课堂流程验收。

## 8. 明确不做

- 不把课时余额当成学习进度。
- 不允许前端直接修改余额。
- 不允许覆盖或删除历史流水。
- 首版不接支付渠道、不保存银行卡或支付凭据。
- 不在消课规则未经机构确认前自动扣减请假或缺勤课时。


## Lesson-session cancellation and refund rules
- A teacher may cancel only a session in `scheduled` state belonging to their classroom; administrators may cancel any active classroom's session.
- Cancellation requires a reason and records `cancelled_by`, `cancelled_at`, and `cancellation_reason` in the session row. The database requires the three audit fields to be populated together.
- Pending attendance rows become `cancelled` without creating a lesson-hour ledger entry. Excused/absent records remain historical attendance outcomes.
- A session cannot be cancelled while any attendance has a consumption ledger without a corresponding reversal ledger. An administrator must first create the compensating reversal; then cancellation may close the reversed attendance while preserving both ledger references.
- Cancellation and attendance confirmation lock the session row before attendance rows, serializing check-in against cancellation. Repeated cancellation is idempotent and returns the original cancellation record.
