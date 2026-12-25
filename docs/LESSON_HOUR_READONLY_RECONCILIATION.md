# 课时账户只读对账手册

本手册用于生产数据迁移/启用前的**只读审计**。它不修复数据、不推断历史课时包归属，也不执行任何 UPDATE、INSERT、DELETE 或 DDL。

## 使用边界

1. 先对生产数据库做可恢复备份，并在只读副本上执行本手册。
2. 使用只读数据库账号；连接后开启只读事务：
   `BEGIN TRANSACTION READ ONLY;`
3. 所有金额单位均为分钟（`units`）。
4. 不得依据当前余额、流水时间顺序或课时包创建时间，为历史消费补造 package allocation。
5. 查询结果只用于形成异常清单。任何人工调整必须走单独审批、追加式补偿流水和可审计迁移流程。
6. 查询完成后执行 `ROLLBACK;` 结束只读事务。

## 1. 账户余额与课时包余额汇总差异

正常情况下，每个账户的聚合余额应等于其所有 package balance 的剩余分钟数之和。此查询列出所有账户，包含没有余额记录的情况。

```sql
SELECT
    account.id AS account_id,
    account.student_id,
    account.balance_units AS account_balance_minutes,
    COALESCE(SUM(package_balance.remaining_units), 0) AS package_balance_minutes,
    account.balance_units - COALESCE(SUM(package_balance.remaining_units), 0)
        AS difference_minutes,
    COUNT(package_balance.id) AS package_balance_rows
FROM lesson_hour_accounts AS account
LEFT JOIN lesson_hour_packages AS package
    ON package.account_id = account.id
LEFT JOIN lesson_hour_package_balances AS package_balance
    ON package_balance.package_id = package.id
GROUP BY account.id, account.student_id, account.balance_units
HAVING account.balance_units <> COALESCE(SUM(package_balance.remaining_units), 0)
ORDER BY account.id;
```

**判定：** 返回行数应为 0。任何差异都必须先查明原因；不得自动把差额塞入某个包。

## 2. 缺少逐包余额记录

```sql
SELECT
    package.id AS package_id,
    package.account_id,
    package.title,
    package.total_units,
    package.source_type,
    package.expires_at,
    package.created_at
FROM lesson_hour_packages AS package
LEFT JOIN lesson_hour_package_balances AS package_balance
    ON package_balance.package_id = package.id
WHERE package_balance.id IS NULL
ORDER BY package.account_id, package.created_at, package.id;
```

**判定：** 返回行需要逐条调查。不能仅凭 package.total_units 推定当前剩余量。

## 3. 正向发放流水缺少 allocation

Migration 0019 只为能够通过 ledger.package_id 精确证明归属的历史正向发放流水补齐 allocation。以下查询列出所有仍缺少 allocation 的正向发放流水，供人工识别历史遗留记录或迁移后异常。

```sql
SELECT
    ledger.id AS ledger_id,
    ledger.account_id,
    ledger.package_id,
    ledger.entry_type,
    ledger.delta_units,
    ledger.created_at
FROM lesson_hour_ledger AS ledger
WHERE ledger.delta_units > 0
  AND ledger.entry_type IN ('purchase_record', 'gift', 'adjustment')
  AND NOT EXISTS (
      SELECT 1
      FROM lesson_hour_ledger_allocations AS allocation
      WHERE allocation.ledger_id = ledger.id
  )
ORDER BY ledger.created_at, ledger.id;
```

**判定：** 迁移后新增流水不应缺失 allocation。历史异常不得通过猜测 package_id 修复。

## 4. allocation 总额与 ledger 不一致

```sql
SELECT
    ledger.id AS ledger_id,
    ledger.account_id,
    ledger.entry_type,
    ledger.delta_units AS ledger_delta_minutes,
    COALESCE(SUM(allocation.delta_units), 0) AS allocated_delta_minutes,
    COUNT(allocation.id) AS allocation_rows
FROM lesson_hour_ledger AS ledger
LEFT JOIN lesson_hour_ledger_allocations AS allocation
    ON allocation.ledger_id = ledger.id
GROUP BY ledger.id, ledger.account_id, ledger.entry_type, ledger.delta_units
HAVING COUNT(allocation.id) = 0
    OR COALESCE(SUM(allocation.delta_units), 0) <> ledger.delta_units
ORDER BY ledger.account_id, ledger.id;
```

**判定：** 对 migration 0020 启用后新增的 ledger，返回行数必须为 0。旧消费/撤销流水可能因历史上没有逐包归属而缺少 allocation；必须结合部署切换时间与历史迁移记录分类，不能把所有旧记录一概认定为数据库约束故障。

## 5. allocation 跨账户引用

```sql
SELECT
    allocation.id AS allocation_id,
    allocation.ledger_id,
    ledger.account_id AS ledger_account_id,
    allocation.package_id,
    package.account_id AS package_account_id,
    allocation.delta_units
FROM lesson_hour_ledger_allocations AS allocation
JOIN lesson_hour_ledger AS ledger
    ON ledger.id = allocation.ledger_id
JOIN lesson_hour_packages AS package
    ON package.id = allocation.package_id
WHERE package.account_id <> ledger.account_id
ORDER BY ledger.account_id, allocation.ledger_id;
```

**判定：** 返回行数必须为 0。migration 0020 的数据库约束会拒绝新写入的跨账户分配；该查询用于核查已有数据。

## 6. 课时账户与账本总额核对（辅助，不单独作为自动修复依据）

```sql
SELECT
    account.id AS account_id,
    account.balance_units AS account_balance_minutes,
    COALESCE(SUM(ledger.delta_units), 0) AS ledger_net_delta_minutes,
    account.balance_units - COALESCE(SUM(ledger.delta_units), 0)
        AS difference_minutes,
    COUNT(ledger.id) AS ledger_rows
FROM lesson_hour_accounts AS account
LEFT JOIN lesson_hour_ledger AS ledger
    ON ledger.account_id = account.id
GROUP BY account.id, account.balance_units
HAVING account.balance_units <> COALESCE(SUM(ledger.delta_units), 0)
ORDER BY account.id;
```

**注意：** 该查询只有在账户初始余额、历史迁移开账记录和全部流水的口径一致时才应为零。若历史系统存在迁移前余额或未入账的初始值，先核实迁移口径，不得直接据此调整账户。

## 审计报告必须记录

- 数据库环境标识、快照/备份标识、审计时间和执行人。
- 数据库迁移版本（至少确认是否包含 0018、0019、0020）。
- 每条查询的返回行数、异常账户/流水 ID、核查结论。
- 历史记录与 migration 0020 启用后新增记录的区分依据。
- 未解决异常及其影响范围。
- 明确结论：可进入副本迁移演练 / 需人工对账 / 禁止启用自动 FIFO。

本手册不会自动更改任何数据。只有在只读审计结果完成复核、生产数据副本演练通过、账户余额/包余额/账本口径守恒后，才能讨论真实数据迁移或开放相关写入。
