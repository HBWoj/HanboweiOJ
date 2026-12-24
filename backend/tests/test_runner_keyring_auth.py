import pytest

from app.runner_gateway_auth import RunnerAuthenticationError
from app.runner_keyring import RunnerKeyring
from app.runner_keyring_auth import verify_runner_request_with_keyring

SECRET_CURRENT = "runner-current-secret-with-at-least-32-bytes"
SECRET_NEXT = "runner-next-secret-with-at-least-32-bytes"
IDENTITY = "trusted-runner-prod"
NOW = 1_800_000_000
BODY = b'{"job_id":"job-123"}'
PATH = "/v1/jobs/claim"


class MemoryNonceStore:
    def __init__(self):
        self.claimed = set()

    def claim(self, key, *, ttl_seconds):
        if key in self.claimed:
            return False
        self.claimed.add(key)
        return True


def signed_headers(key_id, secret, nonce):
    import hashlib
    import hmac

    timestamp = str(NOW)
    signed = b".".join(
        (
            b"POST",
            PATH.encode(),
            key_id.encode(),
            timestamp.encode(),
            nonce.encode(),
            BODY,
        )
    )
    signature = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    return {
        "X-Runner-Key-Id": key_id,
        "X-Runner-Timestamp": timestamp,
        "X-Runner-Nonce": nonce,
        "X-Runner-Signature": signature,
    }


def test_keyring_adapter_accepts_current_and_overlap_keys():
    keyring = RunnerKeyring(
        {"worker-current": SECRET_CURRENT, "worker-next": SECRET_NEXT}
    )
    store = MemoryNonceStore()

    verify_runner_request_with_keyring(
        method="POST",
        path=PATH,
        body=BODY,
        headers=signed_headers("worker-current", SECRET_CURRENT, "0" * 32),
        keyring=keyring,
        identity=IDENTITY,
        nonce_store=store,
        now=NOW,
    )
    verify_runner_request_with_keyring(
        method="POST",
        path=PATH,
        body=BODY,
        headers=signed_headers("worker-next", SECRET_NEXT, "1" * 32),
        keyring=keyring,
        identity=IDENTITY,
        nonce_store=store,
        now=NOW,
    )

    assert store.claimed == {
        f"{IDENTITY}:worker-current:{'0' * 32}",
        f"{IDENTITY}:worker-next:{'1' * 32}",
    }


def test_keyring_adapter_rejects_revoked_key_before_replay_claim():
    keyring = RunnerKeyring({"worker-current": SECRET_CURRENT})
    store = MemoryNonceStore()
    headers = signed_headers("worker-revoked", SECRET_NEXT, "2" * 32)

    with pytest.raises(RunnerAuthenticationError, match="unknown or inactive"):
        verify_runner_request_with_keyring(
            method="POST",
            path=PATH,
            body=BODY,
            headers=headers,
            keyring=keyring,
            identity=IDENTITY,
            nonce_store=store,
            now=NOW,
        )

    assert store.claimed == set()


def test_keyring_adapter_rejects_duplicate_key_id_headers():
    headers = signed_headers("worker-current", SECRET_CURRENT, "3" * 32)
    headers["x-runner-key-id"] = "worker-current"

    with pytest.raises(RunnerAuthenticationError, match="duplicates"):
        verify_runner_request_with_keyring(
            method="POST",
            path=PATH,
            body=BODY,
            headers=headers,
            keyring=RunnerKeyring({"worker-current": SECRET_CURRENT}),
            identity=IDENTITY,
            nonce_store=MemoryNonceStore(),
            now=NOW,
        )


def test_keyring_adapter_rejects_missing_key_id_header():
    headers = signed_headers("worker-current", SECRET_CURRENT, "4" * 32)
    del headers["X-Runner-Key-Id"]

    with pytest.raises(RunnerAuthenticationError, match="missing"):
        verify_runner_request_with_keyring(
            method="POST",
            path=PATH,
            body=BODY,
            headers=headers,
            keyring=RunnerKeyring({"worker-current": SECRET_CURRENT}),
            identity=IDENTITY,
            nonce_store=MemoryNonceStore(),
            now=NOW,
        )
