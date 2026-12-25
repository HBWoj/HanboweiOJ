# 2026-12-24：生产 Runner trust-zone 与密钥轮换进展

- PR #103 `docs: specify production Runner trust zones and sandbox acceptance` 已 squash 合并至 `main`，merge commit：`223fcefa16e4d98dd7dc0fd082b0cc585be58afc`。
- PR #106 `feat: add key-id binding to Runner authentication` 已 squash 合并至 `main`，merge commit：`953499fc1d499815ae034faaad72b3dd83c6b4ec`；对应 CI run `51566013924` 全部成功。
- PR #106 增加 `X-Runner-Key-Id`，将 key ID 纳入 HMAC canonical signed bytes、预期 ID 校验与 replay nonce 命名空间；worker/Compose 配置同步。它只是协议扩展，不是可运营的密钥环或生产网关。
- PR #107 `feat: add bounded Runner keyring resolver` 已 squash 合并至 `main`，merge commit：`3a7ff9b150292c9357c317619b155767fa0fc797`；对应最新 PR CI run `51747092909` 的 backend、frontend、container-images 全部 success。该 PR 新增不可变内存 keyring，最多 8 个有效 key，严格解析 JSON、拒绝重复/非法 ID、弱密钥和未知/撤销 ID；配置输入限制为 16 KiB。
- PR #107 新增 `verify_runner_request_with_keyring` 窄适配层：唯一提取 key ID、拒绝大小写重复/缺失头、从本地 keyring 解析密钥，再委托既有 HMAC + replay verifier。可信 Runner identity 必须由调用方从部署/传输边界提供，绝不从请求中读取。
- 适配层测试覆盖当前/重叠密钥验签、撤销 key 在 replay claim 前拒绝、重复和缺失 key-ID header；keyring 测试覆盖重复 JSON key、非法配置、过大配置及不可变性。
- CI 曾发现 Ruff import 排序及格式问题，均依据失败日志修正；重复 JSON key 的 ValueError 也已避免被通用解析异常覆盖。PR #107 最新 head 的完整 CI 已通过。
- **范围边界：PR #106/#107 没有交付生产执行。** PR #107 的 keyring/verifier adapter 已合并，但生产密钥注入/轮换运维、trusted transport identity、部署级网关授权、独立执行主机/沙箱监督器、资源/网络限制、对抗性验证及端到端 C++17 评测仍未交付。
- 学生代码不得在 API 或普通 worker 容器执行；生产代码执行保持关闭，`ALLOW_PROBLEM_PUBLICATION=false`。
- Issue #102 保持开放，直到生产实现与安全验收完成。下一步：在独立部署边界建立可信 workload identity、网关授权与密钥文件注入/轮换操作；随后实现专用执行节点和 sandbox supervisor，始终禁止 API/普通 worker 执行学生代码。

## 2026-12-25：ASGI 请求适配层接入 keyring

- PR #108 在 PR #107 的 keyring 基础上扩展现有 ASGI 请求适配器，支持严格二选一的 legacy 单密钥模式或 keyring 轮换模式。
- 认证模式和 keyring 类型在读取请求体前校验；保留原始 request-target/raw-body 签名验证、重复认证头拒绝、Content-Length 歧义检查、流式请求体大小上限及 Redis replay verifier。
- 认证成功后缓存原始 body，供 endpoint 后续 JSON 解析；身份仍由可信部署/传输边界作为显式参数传入，不从请求数据推断。
- 增加 ASGI 集成覆盖：keyring 当前密钥验签、nonce 按 identity/key-id 分区、撤销 key 在 replay claim 前拒绝；新增合法 JSON keyring 配置解析测试。
- **边界：这仍是可复用 ASGI 认证适配器，不是生产 HTTP gateway。** 尚未建立可信 mTLS/workload identity、网关路由/授权、生产环境密钥注入和轮换操作；没有执行端点，也没有执行学生代码。
- PR #108 已 squash 合并至 `main`，merge commit：`769034573d2321664cdcbc00373d9c410a037eae`；head `d17bc92fc07c4b60efe27dd8648f8a90e2597769` 的 PR CI run `51747676634` 三个 Job 全部 success。


## PR #109 — workload identity and key rotation design (merged)

- Squash merge: `f8acfe30a8c0b8dcc1b36b02309e4088a5210062`.
- CI run `51748174483`, head `415d1c7fff7d0cef5d8047e0c5dbd5047368621b`: backend, frontend and container-images all succeeded.
- Added deployment requirements for direct mTLS, exact URI SAN identity mapping, environment-specific trust roots, rejecting caller-supplied identity, proxy trust constraints, file-backed secret provisioning, atomic keyring rotation, overlap/revocation and audit/integration tests.
- Documentation only: no production mTLS endpoint, secret manager, gateway or sandbox has been deployed. Student code execution remains disabled outside a separately validated isolated Runner.


## 2026-12-25：file-backed keyring provider implementation (merged)

- Added `runner_keyring_file.py`: bounded (16 KiB) file loading through an `O_NOFOLLOW` descriptor, regular-file validation, POSIX group/world permission rejection, optional owner UID pinning, strict UTF-8 and existing keyring schema validation.
- Added thread-safe `RunnerKeyringProvider`: validate the entire replacement before atomically swapping the immutable in-memory keyring; invalid replacement leaves the last known-good snapshot unchanged.
- Added tests for private files, symlink rejection, broad permissions, non-regular files, invalid UTF-8, size limits, optional owner-UID pinning, successful rotation and failed-reload preservation.
- PR #110 squash merged: `e247106f1cce636e7b7285692e8cd9aecf492aba`. Latest head `4ebdbb128e2f68dfe6b330ff84febc50deeb7436`, CI run `51748718603`: backend, frontend and container-images all succeeded.
- This is a reusable library primitive only. It is not wired into a deployed gateway, does not create a secret manager or file watcher, and does not enable student code execution.


## 2026-12-25：ASGI mTLS peer-certificate server contract (merged)

- Added an explicit requirement that the ASGI server itself terminate TLS, require and validate client certificates before dispatch, and expose the validated peer chain through `scope["extensions"]["tls"]["client_cert_chain"]`.
- Added fail-closed rules for absent/malformed TLS extensions, empty chains, unapproved URI SAN/fingerprint mappings, and prohibited fallback to caller-controlled identity headers/body fields.
- Recorded a compatibility caution: Uvicorn documentation describes mTLS handshake configuration but does not document exposing the peer certificate through the ASGI TLS extension; TLS configuration alone is not proof that application-level identity extraction works.
- Added a pinned-server acceptance gate covering trusted/untrusted/missing/expired/revoked certs, proxy bypass, and identity mapping. No ASGI server is yet selected or certified for production.

- PR #111 squash merged: `b4bd17d0008a327610e001943b8791e9c155f34a`; CI run `51749160299` backend/frontend/container-images all succeeded.
- Contract only; no ASGI server has yet been selected or certified, and no production gateway/sandbox is deployed.


## 2026-12-25：Runner mTLS identity resolver implementation (merged)

- Added `runner_tls_identity.py`: read only the ASGI TLS extension's peer certificate chain, hash the leaf certificate DER with SHA-256, and resolve through an immutable bounded 1–128-entry deployment allowlist.
- Missing TLS extension/chain, non-ASCII/malformed/oversized (over 64 KiB) PEM, malformed configuration and unknown certificate fingerprints fail closed. Request headers, query, body and source IP are never used to establish identity.
- Added tests for valid mapping, missing/malformed peer certificate, unauthorized fingerprint, invalid map values, 64 KiB bound, non-ASCII input, and immutability.
- Added a TLS-bound HTTP authentication entry point that derives identity from the peer certificate before request-body consumption and replay-nonce claim; integration tests prove forged identity headers are ignored and missing TLS peer identity is rejected.
- CI exposed two test/integration issues: the shared HMAC verifier previously allowed only short hostname-style IDs (now accepts bounded URI-form workload IDs up to 128 chars), and the immutable mapping correctly raises TypeError (test expectation corrected). Ruff formatting findings were also fixed; no unrelated behavior changes.
- Explicit boundary: the TLS server must already have enforced certificate chain/validity/revocation during the handshake; fingerprint mapping is authorization only. No production ASGI server is certified, no TLS listener or Runner endpoint is deployed, and no student code is executed.

- PR #112 squash merged: `444f18905ce137ae16661a87f82802507a54b0c3`; final head `b577f6f4bf942ec51b54b91244d039ba6610fe14`, CI run `51751375397`: backend, frontend and container-images all succeeded; backend reports 648 passed.


## 2026-12-25：ASGI mTLS server candidate assessment (merged)

- Evaluated current ASGI TLS extension and h2corn public documentation. h2corn explicitly documents direct TLS termination, the TLS ASGI scope extension, leaf-first PEM client certificate chain, and handshake rejection for certificates that fail verification.
- Recorded h2corn only as the first candidate for a pinned socket-level proof; no server has been approved or added as a production dependency.
- Specified the required socket-level acceptance tests for trusted/no-cert/untrusted/expired/revoked certificates, environment fingerprint mapping, proxy/cleartext extension absence, identity-header spoofing, actual scope capture, and rotation/restart; these tests have not yet been implemented.
- No deployment or execution behavior changed; ordinary API remains on its existing server and Runner remains unexposed/fail-closed.

- Additional candidate review: current PyPI metadata lists h2corn 7.0.0 (2026-12-17) and one maintainer; CPython 3.11+ is compatible with this repository's Python 3.12 floor, but the release line is recent and the maintenance footprint is limited. Direct TLS documents no CRL/OCSP. The design now distinguishes transport handshake validation from app-side leaf-fingerprint authorization revocation (rejected before body read); h2corn remains unapproved and no dependency was added.

- PR #113 squash merged as `be8060d53c498c43e66a448d6f608fdca9e3ed6b`; final head `27e32abe70a2cd068fcfc63e816137db9d971230`, CI run `51752413737`: backend/frontend/container-images all passed.


## 2026-12-25：课时包发放 allocation 一致性修复（PR pending）

- 发现新课时包发放路径创建了 package、package balance 和聚合 ledger，却漏写正向 `LessonHourLedgerAllocation`。这会导致新增 grant 的总账无法逐包追溯，也会破坏 ledger delta 与 allocation delta 的守恒审计。
- 发放路径现在在同一事务中 flush 正向 grant ledger，再写入同额、指向新 package 的正向 allocation；幂等重放不重复写入。
- 回归测试覆盖首笔与第二笔发放的 allocation 数量、包 ID 和分钟数；FIFO 实现文档同步更新。
- 这是对现有课时管理能力的正确性修复，不改变历史数据，不为旧流水补造 allocation。


## 2026-12-25：历史课时包 grant allocation 回填迁移（PR pending）

- 发现 PR #114 修复新 grant 后，部署中已存在的旧 grant ledger 仍然缺少正向 allocation；若不处理，旧包的逐包守恒审计会出现假差异。
- 新增 Alembic 0019：仅针对历史正向 purchase_record/gift/adjustment ledger，使用其原本明确记录的 package_id 写入等额 allocation；不猜测任何旧 consumption/reversal 的包来源，也不修改原始 ledger。
- 迁移前置检查 package 必须存在且属于 ledger 同一 account；任一不满足即抛错并回滚。已有 allocation 自动跳过。
- CI 的 Alembic upgrade head 将验证迁移可执行；本切片不改变现有余额或课时扣减逻辑。
