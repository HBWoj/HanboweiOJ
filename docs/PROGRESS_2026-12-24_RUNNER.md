# 2026-12-24：生产 Runner trust-zone 文档里程碑

- PR #103 `docs: specify production Runner trust zones and sandbox acceptance` 已 squash 合并至 `main`，merge commit：`223fcefa16e4d98dd7dc0fd082b0cc585be58afc`。
- CI run `51534743901`：backend、frontend、container-images 三个 Job 全部 success。
- 新文档定义 API / judge controller / dedicated Runner gateway / supervisor / one-shot isolated VM 的信任边界，窄范围网络 allowlist、执行任务与结果的 digest/lease 绑定、fail-closed 生命周期、资源/网络/清理要求及生产验收证据。
- **范围边界：这是设计与验收契约，不是生产执行实现。** 独立生产 Runner HTTP gateway、隔离执行主机/沙箱监督器、密钥轮换运维、真实主机资源/网络/逃逸对抗测试和端到端 C++17 评测仍未交付；生产代码执行继续关闭，不得在 API 或普通 worker 主机执行学生代码。
- Issue #102 已关联此里程碑，保持开放直至生产实现与安全验收完成。
- 下一优先项：Issue #101 课时包分配/FIFO/到期核销运行时实现；Runner 生产执行仍为正式版 P0 安全门槛。
