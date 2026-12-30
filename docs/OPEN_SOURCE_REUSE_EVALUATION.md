# Open-source reuse evaluation

**Decision date:** 2026-12-29  
**Purpose:** reduce bespoke engineering while preserving the HanboweiOJ teaching product, data boundaries and reliable C++17 judging.

## Adopt now

### Playwright — browser end-to-end testing

- Upstream: https://github.com/microsoft/playwright
- Use: run real Chromium against the production Next.js build in CI.
- Initial coverage: homepage module/status disclosure and login form semantics.
- Integration: pinned test runner installed ephemerally in CI; browser and traces stay in the CI environment. It is not a runtime dependency of the deployed web application.
- Expansion: add authenticated student, teacher, lesson-hour and contest journeys only when stable seeded test fixtures and isolated test services are available.

## Candidate for a controlled proof of concept

### Judge0 CE — isolated code-execution service

- Upstream: https://github.com/judge0/judge0
- Public project description advertises a self-hostable HTTP JSON API, sandboxed compilation/execution, resource limits, detailed results and webhooks.
- License reported by upstream documentation: GPL-3.0.
- Why it is attractive: a maintained execution service may save substantial work on compiler orchestration, execution lifecycle and basic resource accounting.
- Required proof before adoption:
  1. Pin and inspect an exact upstream release and all transitive images/dependencies.
  2. Verify the actual isolation boundary on the target Linux host; do not treat a Docker container alone as sufficient.
  3. Prove no network access, no host mounts/runtime socket, non-root execution, hard CPU/memory/process/disk/output/time limits, process-tree cleanup and safe failure behavior.
  4. Test C++17 compile/runtime verdicts, hidden-test confidentiality, custom checker needs, cancellation, duplicate requests, queue back-pressure and concurrent submissions.
  5. Benchmark one compilation per submission versus repeated per-test executions; measure latency and throughput on the intended hardware.
  6. Build a narrow adapter to the existing authenticated Runner protocol; never let the public API call Judge0 directly or expose its credentials.
  7. Review GPL-3.0 obligations before distribution or integration into a combined work.

**Recommendation:** first candidate for a disposable staging proof of concept, not yet approved for production judging.

## Reference implementation, not a drop-in replacement

### DMOJ and DMOJ Judge

- Platform: https://github.com/DMOJ/online-judge
- Judge backend: https://github.com/DMOJ/judge-server
- The platform includes mature contest workflows (including ICPC/IOI-style scoring), permission controls, editorials and extensive problem features. Its judge backend advertises C++17, custom output validators and interactive tasks.
- Both repositories report AGPL-3.0 licensing. The network-use source disclosure condition makes this a material legal/product decision for a hosted teaching service.
- The full platform is not a drop-in replacement for HanboweiOJ: adopting it would mean replacing or maintaining a second web application, identity model, database and teaching workflow.
- Better reuse path: study its contest scoring, checker protocol, test-package conventions and operational practices; only reuse code after a file-by-file license and security review.

## Keep in the existing platform

Do not replace the existing student/teacher identity, lesson-hour ledger, classroom/course workflows or curriculum model with a generic OJ platform. Those are product-specific teaching capabilities and need to remain authoritative in HanboweiOJ.

## Tooling policy

- Prefer maintained upstream actions and tools over custom scripts.
- Pin action/tool versions; review updates through Dependabot and CI.
- Keep external tools behind narrow adapters and least-privilege service identities.
- Do not merge a dependency or enable student-code execution solely because its README claims sandboxing.
- Record the exact upstream version, license, security review, performance evidence and rollback plan before production adoption.

## Sources checked

- Judge0 project and capabilities: https://github.com/judge0/judge0
- Judge0 API documentation and GPL-3.0 license: https://github.com/judge0/judge0/blob/master/docs/api/docs.md
- DMOJ platform and AGPL-3.0 license: https://github.com/DMOJ/online-judge
- DMOJ judge backend and supported judging features: https://github.com/DMOJ/judge-server
- Playwright: https://github.com/microsoft/playwright

This is an engineering screening note, not legal advice or a production security certification.
