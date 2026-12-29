# Mainland China Accessibility and Reliability Requirements

## Status

This document defines release acceptance criteria. It does not claim that the current deployment has been tested from mainland China or that any hosting, filing, or CDN arrangements have been completed.

## Product requirement

HanboweiOJ must be usable by students and teachers connecting from mainland China. A successful homepage response alone is not sufficient: the complete learning and teaching workflows must work.

## Architecture and implementation requirements

- Keep the frontend, API, database, cache, object storage, and judge service behind stable, configurable service endpoints. Do not hard-code provider-specific hostnames in application code.
- Avoid making core page rendering or login depend on third-party assets or APIs that may be slow, blocked, or intermittently reachable from mainland China.
- Self-host or bundle critical fonts, icons, editor assets, and other static resources where licensing permits. Prefer first-party assets over runtime calls to overseas CDNs.
- Ensure login, session refresh, API requests, problem statements, submissions, polling/WebSocket updates, and judge callbacks use the intended production domains and have bounded timeouts and retry behavior.
- Keep judge execution isolated from the public web tier. A frontend/CDN change must never expose judge internals or weaken execution isolation.
- Provide health checks, structured logs, metrics, backups, restore procedures, and documented rollback steps for production services.
- External integrations (email/SMS, OAuth, analytics, CAPTCHA, object storage, package registries, AI APIs) must be individually reviewed for mainland reachability, data handling, and fallback behavior. Core student workflows must not silently fail when optional analytics or external widgets are unavailable.

## Repository inspection notes

- The frontend's application pages, layout, and global stylesheet were inspected for hard-coded remote font, image, and CDN references. No such references were found in the inspected source files. This is a source-level check, not a live network test or a guarantee about assets added by future dependencies.
- The API client reads `NEXT_PUBLIC_API_BASE_URL`; the current `http://localhost:8000` fallback is for local development only. Production builds must set this to a reachable HTTPS API origin, or a deliberately configured same-origin reverse-proxy path. Never ship the localhost fallback in a public deployment.
- A same-origin reverse proxy is the preferred deployment shape to evaluate: serve the frontend and route the API path through the same public HTTPS origin. This can simplify browser cookie and CORS behavior and reduce dependence on cross-domain requests. It must be implemented and tested with the actual proxy, secure cookie settings, CSRF checks, and API routes before being treated as production-ready.
- The current Compose port bindings are loopback-only for local use. They are not a public production ingress configuration. Put a maintained reverse proxy or managed ingress in front of services; do not expose PostgreSQL, Redis, or judge control endpoints publicly.

## Mainland China network acceptance tests

Before a public release, run real-user or synthetic tests from multiple mainland China networks and regions where practical. Include at least:

1. Homepage and static asset loading.
2. Login, logout, session renewal, and role-based page access.
3. Knowledge tree, lesson content, images, and problem statements.
4. Code submission, queue status, result retrieval, and error handling.
5. Teacher workflows and student learning records.
6. Contest entry, contest pages, and scoreboard.
7. Mobile and desktop browser behavior.
8. DNS resolution, TLS certificate chain, API latency, timeout rate, and recovery after transient network failures.

Record test date, province/city or probe region, ISP/network, browser, URL, measured latency, success rate, and failure evidence. Do not mark the China-accessibility requirement as passed based only on overseas CI or a developer's overseas browser.

## Hosting and regulatory decision gate

- Select the hosting region only after confirming the operating entity, domain registrant, service type, data location, support needs, and expected users.
- If a service is hosted on servers in mainland China, confirm the applicable ICP filing and other required approvals with the hosting provider and qualified compliance support before public launch.
- Overseas or Hong Kong hosting may not require mainland ICP filing in the same way, but it does not guarantee reliable mainland access. Cross-border routing, uncached API calls, DNS, third-party dependencies, and network policy can still cause slow or failed workflows.
- A mainland CDN or global acceleration configuration can have its own domain filing and provider requirements. Verify these with the selected provider rather than assuming an overseas origin removes all obligations.
- Confirm whether public-security filing, commercial licensing, education-related requirements, privacy, cybersecurity, and cross-border data obligations apply to the actual operating model. This document is an engineering checklist, not legal advice.

## Release gate

A release must not be described as "available in mainland China" until:
- The production domain and deployment path are configured.
- Applicable filing and provider prerequisites are confirmed.
- The end-to-end test matrix above has been run from mainland China.
- Critical workflows meet agreed availability and latency targets.
- Monitoring, backups, incident response, and rollback have been exercised.

## Current known limitation

The repository's existing GitHub Actions checks run outside mainland China. They validate code and build behavior but cannot prove mainland network reachability. A mainland-based probe or trusted tester is required for that final acceptance gate.
