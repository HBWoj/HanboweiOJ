# 2026-12-24 Runner key-ID and keyring progress

## Integrated: PR #106

- Squash merge: `953499fc1d499815ae034faaad72b3dd83c6b4ec`.
- PR head: `acd84d71b63ad8a9d8422652dc21c821a4cf1522`.
- CI run `51566013924` completed successfully for the matching head; push run `51566007017` also succeeded.
- Runner client sends `X-Runner-Key-Id`; the identifier is included in the HMAC canonical bytes. The verifier checks the configured expected ID and scopes replay claims by identity + key ID + nonce.
- Worker configuration passes `RUNNER_KEY_ID`.
- Scope boundary: protocol hook only. This is not a production gateway, key store, rotation workflow, or sandbox.

## In progress: bounded keyring resolver

Branch: `feat/runner-keyring-resolution`.

- Added `backend/app/runner_keyring.py`: immutable in-memory map of 1–8 active key IDs, strict identifier and minimum-secret validation, duplicate-key rejecting JSON parser, and fail-closed resolution of unknown/revoked IDs.
- Added focused tests for overlapping keys, unknown/revoked IDs, duplicate JSON identifiers, invalid configuration, and immutability.
- The keyring is intentionally not yet wired to an HTTP gateway because no production gateway route or trusted transport identity provider exists. A later gateway must resolve the presented key ID to a secret, then pass that exact ID and secret to the HMAC verifier; the client-supplied ID is a selector, not an identity assertion.
- No key material is stored in the repository. Production secrets must be provisioned through a dedicated secret manager or protected deployment environment.

## Next

1. Run the standard backend/frontend/container CI for the keyring helper and merge only on a fully green matching head.
2. Implement a dedicated Runner gateway service with trusted transport identity, strict keyring resolution, raw-request authentication, bounded request parsing and durable replay storage.
3. Implement the separate supervisor/microVM execution boundary and host-level security acceptance.
4. Keep student-code execution and problem publication disabled until end-to-end production evidence is complete.
