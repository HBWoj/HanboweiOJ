# 2026-12-24：生产 Runner trust-zone 与密钥轮换进展

- PR #103 `docs: specify production Runner trust zones and sandbox acceptance` 已 squash 合并至 `main`，merge commit：`223fcefa16e4d98dd7dc0fd082b0cc585be58afc`。
- PR #106 `feat: add key-id binding to Runner authentication` 已 squash 合并至 `main`，merge commit：`953499fc1d499815ae034faaad72b3dd83c6b4ec`；对应 CI run `51566013924` 全部成功。
- PR #106 增加 `X-Runner-Key-Id`，将 key ID 纳入 HMAC canonical signed bytes、预期 ID 校验与 replay nonce 命名空间；worker/Compose 配置同步。它只是协议扩展，不是可运营的密钥环或生产网关。
- PR #107 `feat: add bounded Runner keyring resolver`：新增不可变内存 keyring，最多 8 个有效 key，严格解析 JSON、拒绝重复/非法 ID、弱密钥和未知/撤销 ID；配置输入限制为 16 KiB，避免无界解析输入。
- PR #107 新增 `verify_runner_request_with_keyring` 窄适配层：唯一提取 key ID、拒绝大小写重复/缺失头、从本地 keyring 解析密钥，再委托既有 HMAC + replay verifier。可信 Runner identity 必须由调用方从部署/传输边界提供，绝不从请求中读取。
- 适配层测试覆盖当前/重叠密钥验签、撤销 key 在 replay claim 前拒绝、重复和缺失 key-ID header；keyring 测试覆盖重复 JSON key、非法配置、过大配置及不可变性。
- CI 曾发现 Ruff import 排序及异常类型风格问题，已按日志修正；随后发现重复 JSON key 的 ValueError 会被通用解析异常捕获覆盖，已修正为只包装 JSONDecodeError，并保留重复 key 错误。最新变更的 CI 尚待完成，未宣称测试通过。
- **范围边界：PR #106/#107 都没有交付生产执行。** #107 的 keyring/适配层尚未接入真实 HTTP gateway；trusted transport identity、生产密钥注入/轮换、持久化 replay store、独立执行主机/沙箱监督器、资源/网络限制、对抗性验证及端到端 C++17 评测仍未交付。
- 学生代码不得在 API 或普通 worker 容器执行；生产代码执行保持关闭，`ALLOW_PROBLEM_PUBLICATION=false`。
- Issue #102 保持开放，直到生产实现与安全验收完成。下一步：CI 通过后合并 #107；随后建设独立 Runner gateway 与隔离 supervisor。

## 2026-12-25：ASGI 请求适配层接入 keyring

- PR #108 在 PR #107 的 keyring 基础上扩展现有 ASGI 请求适配器，支持严格二选一的 legacy 单密钥模式或 keyring 轮换模式。
- 认证模式和 keyring 类型在读取请求体前校验；保留原始 request-target/raw-body 签名验证、重复认证头拒绝、Content-Length 歧义检查、流式请求体大小上限及 Redis replay verifier。
- 认证成功后缓存原始 body，供 endpoint 后续 JSON 解析；身份仍由可信部署/传输边界作为显式参数传入，不从请求数据推断。
- 增加 ASGI 集成覆盖：keyring 当前密钥验签、nonce 按 identity/key-id 分区、撤销 key 在 replay claim 前拒绝；新增合法 JSON keyring 配置解析测试。
- **边界：这仍是可复用 ASGI 认证适配器，不是生产 HTTP gateway。** 尚未建立可信 mTLS/workload identity、网关路由/授权、生产环境密钥注入和轮换操作；没有执行端点，也没有执行学生代码。
- PR #107/#108 的 CI 必须分别针对最新 head SHA 全绿后才能合并；旧 head 的失败/取消运行不作为最新提交的验收结论。
