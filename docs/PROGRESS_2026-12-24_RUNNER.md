# 2026-12-24：生产 Runner trust-zone 与密钥轮换进展

- PR #103 `docs: specify production Runner trust zones and sandbox acceptance` 已 squash 合并至 `main`，merge commit：`223fcefa16e4d98dd7dc0fd082b0cc585be58afc`。
- PR #106 `feat: add key-id binding to Runner authentication` 已 squash 合并至 `main`，merge commit：`953499fc1d499815ae034faaad72b3dd83c6b4ec`；对应 CI run `51566013924` 全部成功。
- PR #106 增加 `X-Runner-Key-Id`，将 key ID 纳入 HMAC canonical signed bytes、预期 ID 校验与 replay nonce 命名空间；worker/Compose 配置同步。它只是协议扩展，不是可运营的密钥环或生产网关。
- PR #107 `feat: add bounded Runner keyring resolver` 正在进行：新增不可变内存 keyring，限制最多 8 个有效 key，严格解析 JSON、拒绝重复/非法 ID、弱密钥和未知/撤销 ID，并覆盖轮换重叠、撤销、配置错误与不可变性测试。
- PR #107 首轮 CI 的 frontend、container-images 成功；backend 仅在 Ruff import 排序检查失败，尚未运行测试。已按日志修正测试文件 import 排序并提交，等待新一轮 CI。不得把首轮失败误报为代码测试失败。
- **范围边界：PR #106/#107 都没有交付生产执行。** #107 的 keyring 尚未接入真实 HTTP gateway；trusted transport identity、持久化 replay store、独立执行主机/沙箱监督器、资源/网络限制、对抗性验证及端到端 C++17 评测仍未交付。
- 学生代码不得在 API 或普通 worker 容器执行；生产代码执行保持关闭，`ALLOW_PROBLEM_PUBLICATION=false`。
- Issue #102 保持开放，直到生产实现与安全验收完成。下一步：CI 通过后合并 #107；随后实现 keyring 到现有 HMAC verifier 的窄适配层及测试，再建设独立 Runner gateway 与隔离 supervisor。

- 在同一 PR 中继续补上 `verify_runner_request_with_keyring` 适配层：从请求头唯一提取 key ID、拒绝大小写重复/缺失头、从本地 keyring 解析密钥，再委托既有 HMAC + replay verifier；可信 Runner identity 仍必须由调用方从部署/传输边界提供，绝不从请求中读取。
- 新增适配层测试覆盖当前/重叠密钥验签、撤销 key 在 replay claim 前拒绝、重复和缺失 key-ID header。该适配层仍不是 HTTP gateway，也不代表请求来源 identity 已可信。
