# Isolated Judge Runner: Security Design and Release Gates

**Status:** design specification, tested worker orchestration boundary and a reusable server-side HMAC/replay-verification library; no production Runner gateway or sandbox supervisor is implemented.

This document defines the minimum architecture required before HanboweiOJ may execute student-submitted C++ code. The API and database queue currently store submissions and durable judge jobs only. A successful queue claim is not permission to execute code on the API host.

## 1. Trust boundaries

Treat student source code, filenames, compiler diagnostics, program output and exit behavior as untrusted. Treat problem statements, sample data and uploaded test-package archives as untrusted until validated. Treat queue payload fields as untrusted until checked against the database record.

Trust only database records after authorization and state validation; test-package manifests after strict schema validation and cryptographic verification against an independently stored digest; and Runner results after authentication, schema validation, lease fencing and consistency checks.

The API process must never compile or execute student code. The worker control plane must never mount the API host filesystem or receive database credentials that allow arbitrary data access.

## 2. Proposed components

1. **API / outbox:** accepts an authorized submission, snapshots source code, and creates the judge job in the same database transaction.
2. **Scheduler:** claims due jobs using the existing skip-locked lease mechanism. It sends only opaque identifiers and a short-lived, scoped execution request.
3. **Trusted worker controller:** verifies the current lease and loads immutable problem-version limits and verified test-package metadata. It does not execute student code itself.
4. **Sandbox supervisor:** creates one disposable isolated environment per submission. It controls compilation, execution, resource accounting, output caps and teardown.
5. **Private test storage:** stores immutable archives outside the web root. Only the trusted controller can read them; student-facing APIs and browsers never receive storage keys or test contents.
6. **Result gateway:** accepts results only from authenticated worker identities, checks the active lease and validates all result fields before calling the existing atomic result persistence function.

The worker and result gateway should use separate service identities. A student's session token must never authenticate a worker request.

## 3. Sandbox requirements

A production implementation must meet all of these requirements before execution is enabled:

- Use a dedicated worker node or VM boundary. Prefer a stronger isolation runtime (for example, a microVM or a maintained sandbox runtime) for hostile multi-tenant workloads; ordinary Docker isolation alone is not sufficient.
- Run as an unprivileged UID/GID with no Linux capabilities, no privileged mode, no host PID/IPC/network namespaces, no host Docker/container-runtime socket, and no host path mounts.
- Deny outbound and inbound network access at the worker boundary, not merely by convention inside the program.
- Use a read-only root filesystem and a fresh per-job writable scratch area with strict size limits. Mount only the source, compiler toolchain and the one test input currently needed.
- Apply cgroup CPU, memory and process-count limits; wall-clock deadlines; file-size and open-file limits; bounded stdout/stderr; and syscall filtering. Limits must be enforced by the supervisor/kernel, not trusted to the submitted program.
- Use a fixed, reviewed C++17 toolchain image pinned by immutable digest. Students cannot select images, compiler flags that weaken isolation, entrypoints, commands, mounts or environment variables.
- Compile and run in separate bounded phases. Record compiler exit status and normalized diagnostics; do not expose host paths, environment values or internal infrastructure details.
- Kill the entire job cgroup/process tree on timeout, cancellation or supervisor failure. Destroy the writable environment and temporary credentials after every job.
- Do not inject cloud credentials, application secrets, database URLs, signing keys or worker control-plane tokens into the sandbox.
- Apply per-node concurrency limits and back-pressure so many submissions cannot exhaust the host.

If the selected runtime cannot enforce a required limit on the target kernel, the worker must refuse the job and report a system error; it must not silently downgrade isolation.

## 4. Test-package integrity and confidentiality

A test package is eligible for judging only when all checks pass:

1. The package belongs to the exact immutable problem-version identifier being judged.
2. The archive is fetched by an opaque storage key from a private bucket/container; keys are never accepted from student input.
3. Archive size, expanded size, file count and compression ratio are bounded before extraction.
4. Extraction rejects absolute paths, parent traversal, symlinks, hardlinks, device files, duplicate normalized paths and unexpected file types.
5. A strict manifest schema defines test ordering, file names, per-test limits and scoring metadata. Unknown fields and duplicate test indexes are rejected.
6. The complete archive digest is checked against a trusted SHA-256 value stored independently of the uploaded object. The manifest digest and archive digest must be bound to the immutable version.
7. The verified status is written only by a trusted verifier after all checks; a client-supplied verified status is never accepted.
8. Test data and expected outputs are never placed in public object storage, source maps, API responses, logs, traces or error messages.

The verifier must be idempotent and must not publish a problem version as a side effect of merely receiving an upload. Publishing requires a separate review decision after verification.

## 5. Worker protocol and lease fencing

- A worker claim must identify the job, submission, immutable problem version, attempt number and a fresh lease token.
- The controller re-reads the job and submission from the database before dispatch. It verifies the token is current and the submission is still judgeable.
- Heartbeats and result writes are accepted only for the current lease. A reclaimed or expired worker must not be able to overwrite a newer result.
- Worker-to-gateway communication is mutually authenticated, encrypted and restricted by network policy. Credentials are short-lived, scoped and rotated.
- Result payloads use a strict schema: terminal verdict, bounded score, bounded resource metrics, bounded sanitized public message and unique test indexes. No source code, raw test input, expected output, storage key or arbitrary debug blob is accepted in the result.
- The gateway recomputes or verifies score aggregation against the trusted test manifest; it does not blindly trust a worker-supplied total.
- Duplicate delivery is idempotent. Stale tokens, mismatched problem versions, invalid test indexes, impossible scores and oversized messages are rejected and audited.
- Worker logs contain opaque IDs and operational metadata only. Never log source code, hidden test contents, expected outputs, secrets or raw student stdout by default.

### 5.1 Required HMAC request verification and replay defense

The existing HTTP client emits a key identifier, timestamp, a 128-bit random nonce (32 lowercase hexadecimal characters), and an HMAC-SHA256 signature over the uppercase method, exact request path, key identifier, timestamp, nonce, and exact request-body bytes. The key identifier is carried in `X-Runner-Key-Id`, is restricted to a short ASCII token, and is included in the signed canonical byte sequence. This is request authentication only until a remote gateway verifies every field and enforces one-time nonce use.

A production gateway must reject a request unless all of the following hold:

1. The request arrives over authenticated TLS from an allowed network identity. TLS and network policy are additional controls; neither replaces the message signature.
2. The key identifier resolves to an active service-specific secret. Keys must be independently provisioned for each environment and rotated with an overlap window; unknown, revoked or expired key identifiers fail closed. The client now carries and signs `X-Runner-Key-Id`; the gateway must resolve this identifier against an environment-specific keyring and reject unknown, revoked, or expired identifiers before dispatch. Rotation overlap must be explicit and time-bounded.
3. The timestamp is canonical decimal Unix seconds and falls inside a small configured clock-skew window. Reject malformed, stale and future timestamps; monitor clock synchronization on both sides.
4. The nonce is exactly 32 lowercase hexadecimal characters. Calculate the expected HMAC over the exact documented byte sequence and compare it using a constant-time comparison. Do not parse and reserialize JSON before signature verification.
5. After signature verification, atomically reserve the (key_id, nonce) pair in a shared replay store with a TTL longer than the accepted timestamp window. The reservation must use an atomic insert-if-absent operation (for Redis, SET key value NX EX ttl or an equivalent transaction). A duplicate reservation is a replay and must be rejected. All gateway replicas must share the same replay store.
6. If the replay store is unavailable, times out, or cannot confirm the atomic reservation, reject the request. Never continue without replay protection or fall back to process-local memory.
7. Apply strict body-size limits and request-schema validation after authentication, then independently check job ownership, current lease token, allowed state transition and idempotency. A valid signature alone does not authorize a job or result.
8. Do not place secrets, signatures, nonces or raw request bodies in ordinary logs. Emit bounded audit events for authentication failures and replay detections without leaking credential material.

The current client generates a fresh nonce per HTTP request and signs the configured key identifier. The verifier accepts only the expected active key identifier, binds it into the signature and scopes replay claims by identity plus key identifier. This remains a library capability; the repository does not yet contain the corresponding production gateway route or operational keyring. The nonce-generation tests therefore verify client behavior only; they are not evidence that replay attacks are prevented. Deploying the client against a gateway without these server-side controls is prohibited.

## 6. Result and student-facing disclosure

Student-facing APIs may expose only the final verdict, score, bounded time/memory summaries, safe test-point status and carefully curated public feedback. Hidden test input, expected output, hidden filenames, private storage references, worker hostnames, internal paths and raw stderr remain private.

A compile error message must be normalized and capped. Runtime output must be capped before persistence. Public messages must be generated from a safe allowlist or sanitized template; do not copy arbitrary runner logs into a public field.

Infrastructure failures are system errors, never wrong answers. A system error must not count as a student's failed attempt in learning analytics.

## 7. Required pre-production gates

Do not enable execution or problem publishing until all gates have evidence attached to the release:

- Threat model and independent security review.
- Sandbox escape tests for namespace, filesystem, syscall, process and network boundaries.
- CPU, memory, process, disk, output-flood and fork-bomb resource exhaustion tests.
- Archive traversal, decompression-bomb, symlink and digest-mismatch tests.
- Cross-tenant test-data access and hidden-test disclosure tests.
- Worker authentication, replay, stale-lease, duplicate-result and forged-result tests.
- Cancellation, timeout, worker crash and full cgroup teardown tests.
- Load tests with bounded queue depth and verified back-pressure.
- Secret scanning, immutable image provenance, patch/update procedure and incident-response runbook.
- Backup/restore and privacy-retention review for student source code and learning records.

## 8. Current implementation boundary

Implemented today:

- Transactional submission/outbox creation, database-backed claims, lease renewal/recovery, stale-token fencing and atomic persistence of validated result metadata.
- Strict ZIP manifest validation bound to an immutable problem-version UUID, with archive-size, expanded-size, file-count, compression-ratio and path checks.
- Private content-addressed POSIX filesystem storage with digest verification, symlink refusal and restrictive directory/file permissions.
- Teacher-owned test-package upload, independent reviewer audit history, and version review/publication state gates.
- A worker orchestration module that claims jobs, validates the approved package before handing a task to an injected Runner contract, renews and recovers leases, updates compile/judge stages and persists results only under the current lease.
- An HTTPS Runner client with HMAC-signed requests, claim-token propagation, bounded polling, cancellation on lease loss and strict result-shape validation.
- Automated tests for storage, validation, upload/review/publication gates, request-size limits, worker claims, lease recovery and result persistence.

Not implemented today:

- A production long-running worker service and deployment lifecycle.
- The actual isolated C++17 Runner service, HMAC verification/replay protection on the server side, sandbox supervisor and disposable execution environment.
- Worker identity authentication for a remote Runner gateway, if the Runner is deployed as a separate network service.
- Independent score recomputation against the trusted manifest and end-to-end result provenance.
- Sandbox escape/resource-exhaustion testing and independent security review of a real execution boundary.

Problem publication is disabled by default through `ALLOW_PROBLEM_PUBLICATION=false`. Do not enable it until the isolated Runner, score validation and security release gates have passed. Existing API submission records remain durable queue entries; they are not proof that source code has been compiled or executed.

Until the missing execution components are implemented and independently reviewed, the UI and API must state clearly that submissions are queued but not executed.


## 2026-12-17 reusable gateway authentication primitive

The backend now contains app.runner_gateway_auth, a reusable verifier matching the current Runner client canonical request format. It validates timestamp syntax and skew, a 128-bit lowercase hexadecimal nonce, a SHA-256 HMAC signature, exact method/request-target/raw-body binding and request-size limits. After signature validation it atomically claims an identity-scoped nonce through Redis SET NX EX; replay-store errors fail closed. Unit tests cover tampering, stale/future timestamps, nonce replay, identity separation and Redis outage behavior.

This is a library primitive, not a deployed or wired gateway. The optional ASGI adapter now performs duplicate authentication-header rejection, exact raw request-target extraction, bounded body streaming, and HMAC verification before endpoint parsing. It also rejects duplicate, malformed, or declared-oversized Content-Length values, while the streamed byte counter remains authoritative when the header is absent or understated. No production HTTP endpoint invokes the adapter, and no authenticated transport identity provider, production key provisioning/rotation, reverse-proxy pre-buffer body limit, production replay-store operations, or isolated execution backend has been accepted. Therefore server-side replay protection remains a release blocker until a separately deployed gateway integrates these controls and passes end-to-end and failure-mode security tests. The API and Worker still must not execute student code.


### 5.2 Bounded job-envelope size

The trusted test-package validator permits archives up to 64 MiB. The current HTTP control-plane protocol embeds the archive as base64 inside JSON, so the wire request can exceed 64 MiB even though the archive itself is valid. The client and request-authentication helper therefore share a hard 90 MiB request-body ceiling, leaving bounded room for base64 expansion, source code and manifest metadata. A future gateway must enforce the same or a stricter streaming body limit at the reverse proxy / HTTP server **before buffering the body**, then pass the exact bounded raw bytes to HMAC verification. It must never rely on the verifier's post-read check as a substitute for transport-level limits. Responses remain capped at 1 MiB.


## 2026-12-18 ASGI request extraction adapter (library only)

The backend now has an optional reusable adapter in `app.runner_gateway_http` for a future Runner gateway. It extracts the exact ASCII ASGI raw path and query string, reads the authentication headers from the raw ASGI scope and rejects case-insensitive duplicates, streams the request body under a bounded ceiling, then invokes the HMAC verifier in a thread pool so synchronous Redis nonce claims do not block the event loop. After successful verification it caches the exact raw body for endpoint parsing and records the server-resolved Runner identity on request state.

Automated tests cover a valid signed request with query-string binding, nonce replay, body tampering, duplicate authentication headers, body-size rejection before nonce claim and replay-store outage (fail closed).

**This remains a library adapter, not a production gateway.** No production HTTP route invokes it; no authenticated transport identity provider, key provisioning/rotation workflow, reverse-proxy pre-buffer body limit, production replay-store operations, isolated execution backend or sandbox supervisor is included. The caller must resolve Runner identity from a trusted transport/network layer, never from a client-supplied header. The API and ordinary Worker must continue to refuse local student-code execution, and `ALLOW_PROBLEM_PUBLICATION=false` remains in force.


## 2026-12-18 declared and streamed request-body limits

The ASGI adapter rejects multiple Content-Length fields, non-decimal or malformed values, and declared lengths above its configured ceiling before reading the body stream. It still counts the actual bytes received and stops as soon as the configured ceiling is exceeded; this is necessary because Content-Length may be omitted or understate the body. Regression tests use raw ASGI scopes to cover missing and understated Content-Length, oversized streamed content, and successful bounded body authentication without a declared length.

These application checks do not replace an ingress/reverse-proxy limit that rejects oversized bodies before buffering. The production deployment must configure and test that transport-level limit, ensure the proxy and ASGI server agree on request framing, and reject ambiguous HTTP framing at the edge. The adapter remains library-only and does not authorize code execution.


## 10. Current Compose deployment gap audit (2026-12-24)

The current repository `compose.yaml` is a development/control-plane deployment, not a production sandbox topology. The following observations are verified against the current main branch and are release blockers rather than implied completed controls:

- `judge-worker` is behind the optional `judge-worker` Compose profile. It has `read_only: true`, `no-new-privileges`, all capabilities dropped, a bounded PID count, 512 MiB memory limit, one CPU, a small `/tmp` tmpfs, and a read-only test-package volume. These are useful controller hardening measures, not isolation for hostile student programs.
- The `judge_control` network is a normal bridge and is not marked `internal`. The database and API are also attached to it. The worker therefore does not yet have an independently enforced egress-deny boundary. Do not simply mark this shared network internal: the worker's configured Runner URL is HTTPS and may require controlled connectivity to a separately hosted Runner. Introduce a dedicated, narrowly allowlisted egress path or a private transport to the Runner, while keeping the execution node's sandbox network-disabled.
- No Runner gateway or sandbox supervisor service is defined in this Compose file. `RUNNER_BASE_URL` and `RUNNER_SHARED_SECRET` configure an outbound client only; they do not create or attest a remote Runner.
- The worker mounts test-package storage read-only and uses a dedicated database login role. Production still needs independently provisioned secrets, TLS/service identity, key identifiers and rotation, node-level network policy, pinned immutable toolchain/runtime images, durable replay protection, operational monitoring and tested disaster recovery.
- The Compose resource limits on the controller must not be mistaken for per-submission CPU, memory, process, file, output or wall-clock enforcement. Those limits belong to the sandbox supervisor and must be verified at the execution boundary.

### Required next deployment slice

1. Specify the production trust-zone diagram and the exact allowed worker-to-gateway destinations/ports; no broad internet egress from the execution host.
2. Provision a separate Runner node/VM and implement the gateway plus supervisor there. The API and ordinary worker containers remain incapable of local compilation/execution.
3. Add key-id-aware, environment-specific credential provisioning and rotation to the versioned request protocol before production rollout.
4. Pin the compiler toolchain and sandbox runtime by immutable digest; reject startup if required kernel/runtime features or resource controls are unavailable.
5. Add deployment acceptance tests proving network denial from the sandbox, bounded resource use, process-tree teardown, workspace cleanup, stale-lease rejection and replay rejection.
6. Keep production execution disabled until all gates above pass on the actual target host/kernel.


## 2026-12-24 implementation contract: production trust zones

This section turns the deployment gaps above into an implementable network and identity contract. It is a design/acceptance artifact, not evidence that a production Runner exists.

### Trust-zone topology

```mermaid
flowchart LR
    Student[Student browser] -->|HTTPS| API[Public API / web tier]
    API -->|Persist submission and enqueue| DB[(PostgreSQL)]
    Worker[Trusted judge controller] -->|Lease jobs / fetch approved package| DB
    Worker -->|mTLS or private authenticated HTTPS; signed bounded envelope| Gateway[Dedicated Runner gateway]
    Gateway -->|Local authenticated RPC only| Supervisor[Sandbox supervisor]
    Supervisor -->|One-shot isolated microVM| VM[Untrusted C++17 submission]
    VM -->|No network interface / no route| Deny[Network denied]
    Gateway -->|Validated result bound to lease and attempt| Worker
```

The public API and web tier never connect to the sandbox supervisor. The database is not reachable from the execution microVM. The worker is a trusted controller but is not an execution boundary. The gateway accepts requests only from a provisioned worker identity; the sandbox receives only the source and the exact approved test inputs required for its attempt.

### Network policy contract

| Origin | Destination | Policy |
|---|---|---|
| Public API/web | PostgreSQL, Redis, public HTTPS ingress | Only application-required ports |
| Judge controller | PostgreSQL/Redis | Dedicated least-privilege credentials and required ports only |
| Judge controller | Runner gateway | One fixed private endpoint and port; authenticated TLS; no general internet egress |
| Runner gateway | Supervisor | Local Unix socket or loopback-only authenticated channel; never public ingress |
| Sandbox microVM | Any network destination, including host, metadata, DB, Redis, gateway and peer sandboxes | Deny all; no virtual NIC or equivalent enforced network isolation |
| Sandbox microVM | Its own mounted input and writable scratch area | Explicitly bounded local access only |

Do not put the controller, API and Runner on one unrestricted bridge and call that a trust boundary. Prefer a dedicated private link/VPN or a narrowly allowlisted egress gateway from the controller to the Runner. The execution node itself must not have general outbound access. Host management access is separate from job traffic and must be restricted to an operator network.

### Request and result binding

- The controller sends a bounded, authenticated envelope containing a unique job ID, attempt/lease ID, problem and test-package digests, language/toolchain identifier, source digest and resource-policy profile.
- The gateway authenticates the controller from transport identity plus the existing request-signature protocol. A client-supplied identity header is never authoritative.
- The gateway rejects expired leases, duplicate attempt IDs, oversized bodies, unsupported toolchains, unknown policy profiles and package digest mismatches before creating a sandbox.
- The supervisor returns a schema-validated result bound to the same job, attempt, source digest, test-package digest and toolchain digest. The controller independently verifies that binding before accepting it.
- Retries use a new fenced attempt/lease. A late result from an older attempt cannot overwrite the accepted result. Duplicate delivery of the same completed attempt is idempotent.
- Infrastructure failure, supervisor crash, unavailable enforcement, malformed result or cleanup failure is a system error, never a student WA.

### Sandbox lifecycle and failure behavior

1. Verify the signed request, controller identity, lease, package digest, policy profile and configured toolchain digest.
2. Create a one-shot microVM from an immutable, reviewed base image. Do not reuse writable state between submissions.
3. Attach only bounded source/test input artifacts and a private scratch disk. Mount the toolchain read-only.
4. Enforce wall-clock, CPU, memory, process count, disk, file size, stdout/stderr and output-byte ceilings at the supervisor/hypervisor boundary.
5. Provide no network device, host filesystem mount, Docker/container socket, cloud credential, device passthrough or privileged capability to the guest.
6. On completion, timeout, cancellation or supervisor error, terminate the whole VM, wait for confirmed teardown, and destroy its writable disks and temporary artifacts.
7. Return a bounded result with execution metadata and a cleanup outcome. If teardown cannot be confirmed, quarantine the worker slot/node and surface an infrastructure failure.

### Required evidence before production enablement

- A deployment test proves the guest cannot reach public/private networks, host services, metadata endpoints, other guests or control-plane services.
- Adversarial tests prove bounded CPU, memory, process, disk, output and wall-clock behavior and complete process/VM teardown.
- Tests prove package path traversal and decompression limits, immutable toolchain digest enforcement, lease fencing, replay rejection, credential rotation and result binding.
- A failure-injection test proves missing kernel/hypervisor features, missing network policy, unavailable replay store, failed cleanup and invalid credentials all fail closed.
- Operations evidence includes node patching, image provenance, key rotation, audit logs, alerting, capacity limits, backup/restore and incident response.
- Production execution remains disabled until the exact target kernel, hypervisor and deployment topology pass this evidence set.



## 2026-12-24 Runner key-identifier protocol foundation

The Runner client now sends `X-Runner-Key-Id` and includes that identifier in the HMAC canonical byte sequence. The reusable verifier requires the expected active key identifier, rejects unknown/mismatched identifiers before replay-store access, and namespaces nonce claims by authenticated identity plus key identifier. This provides the protocol hook needed for bounded key-rotation overlap and independent per-environment keyrings.

Regression tests cover client emission, signature binding, mismatched/revoked identifiers, invalid identifier syntax, and nonce namespace separation. This is **not** a deployed keyring or production gateway: the worker currently uses the compatibility identifier `default` unless explicitly configured in a later deployment slice; no gateway endpoint, trusted transport identity, rotation operator workflow, or isolated execution supervisor is delivered by this change. Production execution remains disabled.


## 11. Production workload identity and credential operations

This section specifies how a production gateway establishes the controller identity and provisions HMAC keyrings. It is a deployment contract only; it does not claim that certificates, secret stores or a production gateway have been provisioned.

### Authenticated transport identity

- Prefer direct mutual TLS from the dedicated judge controller to the Runner gateway over a private endpoint. The gateway validates the client certificate chain against a dedicated Runner-client CA, checks validity/revocation policy, and maps the certificate's exact URI SAN to a pre-provisioned controller identity such as `spiffe://hanbowei.example/runner/controller/prod`.
- The gateway derives `identity` exclusively from the validated TLS peer certificate. The HMAC verifier's `identity` argument must equal this derived value. Never accept an identity supplied by a JSON field, query parameter, ordinary HTTP header or untrusted proxy header.
- Do not terminate mTLS at a general-purpose public ingress and then trust `X-Forwarded-Client-Cert` by default. If a dedicated proxy must terminate mTLS, the gateway must accept traffic only from that proxy over a separately authenticated private hop; the proxy must strip all client-supplied identity headers and inject a cryptographically protected, single-source identity assertion. This proxy mode needs its own spoofing and path-bypass tests. Direct mTLS is the simpler default.
- Use distinct identities and trust roots for development, staging and production. A development certificate or HMAC key must never authenticate to production. Reject missing, expired, unknown-CA, wrong-SAN and revoked certificates before reading or dispatching a job.
- Certificate rotation uses an overlap window: trust the new certificate/CA before switching the controller, verify successful new-identity handshakes, then revoke the old certificate. Record certificate serial/fingerprint and mapped identity in audit events, never private key material.

### HMAC keyring provisioning and rotation

- Provision the bounded JSON keyring through the host's secret manager or an orchestrator-mounted secret file readable only by the gateway service account (for example, root-owned directory and a read-only file with restrictive permissions). Do not commit secrets, place them in image layers, expose them in diagnostics, or log their values. Avoid ordinary environment variables for long-lived production secrets when a file-backed secret facility is available.
- The gateway validates the complete keyring at startup using the existing strict parser. Startup fails closed on missing/oversized/malformed configuration, duplicate IDs, invalid IDs, weak secrets or an empty key set. Never fall back to a development/default secret.
- Rotation procedure: provision a new key ID and high-entropy secret to the gateway; deploy the matching client key; verify signed requests using the new ID; retain the old ID only for the explicitly bounded overlap period; then remove the old ID and confirm it is rejected before replay-store access. Each environment has an independent keyring.
- Reload must be atomic: build and validate a new immutable keyring off-path, then swap the active reference only after full validation. A failed reload leaves the last known-good configuration active only if policy explicitly permits it; otherwise the gateway stops accepting new work. Never partially apply a keyring.
- Audit rotation actor, environment, key ID, timestamps and outcome. Never record secret bytes or derived HMAC signatures. Restrict who can read, write or rotate the secret source and alert on failed reloads, unknown key IDs and repeated authentication failures.

### Required integration tests

- A client certificate with the expected URI SAN authenticates; missing, expired, wrong-CA, wrong-SAN and revoked certificates fail before request-body dispatch.
- A request identity header/body field cannot override the identity derived from the TLS peer certificate; proxy identity assertions cannot be spoofed from an untrusted network path.
- Development credentials and certificates cannot authenticate to staging or production.
- During key overlap, both explicitly active key IDs work; after revocation, the old ID fails before nonce claim. Malformed replacement configuration never partially replaces the active keyring.
- Secret values never appear in application logs, startup errors, metrics labels, audit records or container image layers.

These controls establish only the controller-to-gateway trust boundary. They do not make the sandbox safe: a separate execution node, supervisor-enforced isolation, per-submission resource/network limits, teardown guarantees and target-host adversarial acceptance remain mandatory.


## 12. File-backed keyring loading primitive

The reusable backend now includes a bounded file loader and in-process keyring provider. This is a library primitive for a future separately deployed gateway, not a complete secret-management or deployment solution.

- Open the configured file with `O_NOFOLLOW`; fail closed on platforms that do not support it. Verify through the opened descriptor that the target is a regular file and that its size is between 1 byte and 16 KiB.
- On POSIX, reject any group/world permission bits. Deployments should provision the file for the gateway service account with restrictive ownership and permissions; pass an expected owner UID where the deployment can define one.
- Read through the already-open descriptor with a hard byte bound, decode strict UTF-8, and delegate to the existing duplicate-ID/weak-key/configuration validator. Never include credential contents in exceptions or logs.
- The provider parses and validates a complete replacement before acquiring the swap lock. A successful reload atomically swaps the immutable keyring reference; a failed reload leaves the prior snapshot intact. The gateway's operational policy must still decide whether a reload error should stop new work and alert operators.
- The host/orchestrator must still ensure root-controlled parent directories, secret delivery, process isolation, audit, rotation authorization, and safe restart/reload behavior. This code does not create a secret manager, watch files, expose a reload endpoint, or prove production deployment security.

Tests cover private regular files, symlink rejection, broad permission rejection, non-regular targets, invalid UTF-8, size bounds, successful key replacement and preservation of the prior keyring after invalid replacement.


## 13. ASGI server contract for mTLS identity extraction

The gateway must not assume that enabling TLS or requiring a client certificate automatically makes the authenticated peer certificate available to application code.

- The selected ASGI server must terminate the gateway's TLS connection itself, require and validate client certificates against the configured Runner-client trust store before dispatching the ASGI request, and expose the validated peer chain through the ASGI TLS extension at `scope["extensions"]["tls"]["client_cert_chain"]`.
- The gateway rejects requests if the `tls` extension is absent, malformed, empty, or contains an unusable leaf certificate. It never falls back to an identity header, query parameter, body field, or source IP.
- The application maps the leaf certificate's exact URI SAN (or a separately approved immutable certificate fingerprint mapping) to an allowlisted environment-specific Runner identity. A certificate that chains to the CA but has no approved identity mapping is still rejected.
- The TLS server must enforce certificate-chain validation and client-certificate-required behavior during the handshake. Application-level identity mapping is an additional authorization check, not a replacement for TLS verification.
- If TLS terminates at a proxy, the backend must not treat ordinary forwarded headers as proof of the original peer. Proxy mode requires a dedicated private authenticated hop, strict header stripping/injection, bypass prevention and independent spoofing tests; direct TLS termination at the gateway remains preferred.

### Server selection and acceptance gate

The ASGI TLS extension defines `client_cert_chain` as PEM certificates supplied by the TLS-terminating server. Uvicorn's published HTTPS documentation describes requiring client certificates with `ssl_cert_reqs=CERT_REQUIRED` and a CA file, but does not document exposing the peer certificate through the ASGI TLS extension. Therefore, do not assume Uvicorn is suitable for application-level certificate identity mapping merely because its TLS handshake can require client certificates.

A candidate server is acceptable only after a pinned-version integration test proves all of the following: (1) a trusted client certificate completes the handshake and appears in the TLS extension; (2) missing, untrusted, expired and revoked certificates fail before ASGI dispatch; (3) a plain HTTP connection or TLS connection without a client certificate has no usable peer identity; (4) a TLS-terminating proxy does not accidentally create a trusted identity at the backend; and (5) URI SAN/fingerprint mapping rejects unknown identities. Do not select a server solely from marketing or feature-list claims.

References:
- [ASGI TLS extension specification](https://asgi.readthedocs.io/en/latest/specs/tls.html)
- [Uvicorn HTTPS and client-certificate configuration](https://uvicorn.run/https/)
- [Uvicorn ASGI scope documentation](https://uvicorn.dev/concepts/asgi/)
- [h2corn ASGI TLS extension documentation (candidate implementation reference, not a production approval)](https://h2corn.monicz.dev/api/scopes/)

This section is a compatibility and deployment acceptance contract. No ASGI server has yet been selected or certified for production Runner identity extraction.


## 14. Application-level TLS peer identity resolver

The backend now contains a small identity resolver for a future gateway:

- It reads only the standardized ASGI `scope["extensions"]["tls"]["client_cert_chain"]` value and uses the first (leaf) PEM certificate.
- It computes the leaf certificate's SHA-256 fingerprint and resolves it through a bounded immutable deployment-provided allowlist (1–128 entries). PEM must be ASCII, have certificate boundaries, and stay within 64 KiB. Unknown fingerprints, malformed/oversized PEM, absent TLS extension, empty chain, and malformed configuration fail closed.
- The resulting identity is a configured controller identity; the shared Runner verifier accepts bounded URI-form identities (up to 128 characters) such as SPIFFE IDs, and the resolver never reads identity from request headers, query parameters, JSON fields or client IP. Certificate bytes and fingerprints are not echoed in authentication errors.
- The TLS server remains responsible for certificate-chain validation, client-certificate-required handshake behavior, validity and revocation checks before ASGI dispatch. Fingerprint allowlisting is an additional application authorization layer, not a substitute for PKI validation.
- The allowlist must be provisioned separately for each environment and updated through reviewed deployment configuration. Fingerprint rotation must support an explicit bounded overlap and revocation procedure; no dynamic reload endpoint is provided by this module.

The HTTP adapter also exposes a TLS-bound entry point that derives the identity from this resolver before reading the request body or claiming a replay nonce; callers do not pass an arbitrary identity string to that entry point.

This module does not select or certify an ASGI server, establish TLS, validate a certificate chain, or open a Runner endpoint. It must be integrated only after a pinned server integration test proves that the ASGI TLS extension contains the actual peer certificate from the completed authenticated TLS handshake.


## 15. ASGI TLS server candidate assessment (not yet approved)

The current public documentation makes **h2corn** the first candidate for a controlled integration proof, not an approved production dependency:

- Its ASGI documentation states that the `tls` extension is present only when h2corn terminates TLS itself, and that the extension carries negotiated TLS information including any client certificate.
- Its scope documentation describes `client_cert_chain` as PEM certificates in leaf-first order, empty unless client-certificate requirements are configured, and states that a certificate failing verification fails the TLS handshake and does not reach the application.
- The ASGI TLS extension specification likewise defines `client_cert_chain` as a leaf-first iterable of PEM certificates and prohibits advertising the TLS extension on non-TLS connections.

This is a better documented match for the peer-certificate resolver than assuming that generic Uvicorn mTLS settings expose the peer certificate. The repository currently targets CPython 3.12, which is within h2corn's documented CPython 3.11+ floor. However, the PyPI record currently shows a 7.0.0 release uploaded on 2026-12-17 and one maintainer; that is a limited maintenance footprint and a very recent release line, so it must not be treated as a mature or approved production dependency. Public documentation is not an integration test and does not establish that any particular h2corn release is safe for this deployment.

### Required proof before adoption

1. Pin an exact h2corn release and its artifact hashes; review its release history, source, license, supported Python/platform matrix and security response process.
2. Configure direct TLS termination on a private Runner-only listener. Do not place a TLS-terminating proxy in front of this listener for the first proof.
3. Configure client-certificate verification against a dedicated Runner-client CA and require a certificate during the TLS handshake. The app must not treat an empty `client_cert_chain` as an anonymous or fallback identity.
4. h2corn documents no CRL or OCSP support in its direct-TLS listener. Do not claim transport-layer certificate revocation. The existing exact leaf-certificate fingerprint allowlist can provide application authorization revocation: remove a fingerprint and reject that identity before reading the request body or claiming a replay nonce. Document the residual fact that TLS handshake still succeeds for a CA-valid but no-longer-allowlisted certificate; assess short-lived certificates and CA rotation for the deployment's revocation requirements.
5. Run real socket-level tests proving: trusted certificate accepted; no certificate rejected at handshake; untrusted CA rejected; expired certificate rejected; revoked certificate rejected under the chosen revocation mechanism; wrong environment certificate rejected by the fingerprint allowlist; TLS extension absent on cleartext; extension absent when TLS is terminated upstream; request-supplied identity headers ignored.
6. Capture the actual ASGI scope from the pinned server in tests and prove that the first PEM certificate hashes to the configured leaf fingerprint. Test key/certificate rotation and restart behavior as well.
7. Keep the listener private, restrict ingress to the controller network, enforce request/body limits at the server/edge, and deploy no student-code execution path until the separate sandbox supervisor and host-level isolation acceptance are complete.

Until these tests and a deployment review pass, keep the existing Uvicorn deployment unchanged for the ordinary API and do not expose a Runner listener. The candidate evaluation does not change the fail-closed state.

References:
- [h2corn ASGI surface and TLS extension availability](https://h2corn.monicz.dev/asgi/)
- [h2corn scope types and client certificate semantics](https://h2corn.monicz.dev/api/scopes/)
- [h2corn package capabilities, Python floor, release date and maintainer metadata](https://pypi.org/project/h2corn/)
- [ASGI TLS extension specification](https://asgi.readthedocs.io/en/latest/specs/tls.html)
