import hashlib
import ssl

import pytest

from app.runner_gateway_auth import RunnerAuthenticationError
from app.runner_tls_identity import (
    RunnerTLSIdentityMap,
    resolve_runner_identity_from_asgi_scope,
)

CERTIFICATE = """-----BEGIN CERTIFICATE-----
AQIDBA==
-----END CERTIFICATE-----"""
DER = ssl.PEM_cert_to_DER_cert(CERTIFICATE)
FINGERPRINT = hashlib.sha256(DER).hexdigest()
IDENTITY = "spiffe://hanbowei.example/runner/controller/prod"


def test_resolve_identity_from_validated_asgi_tls_peer_certificate():
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})
    scope = {
        "extensions": {
            "tls": {
                "client_cert_chain": [CERTIFICATE],
            }
        },
        "headers": [(b"x-runner-identity", b"attacker-controlled")],
    }

    assert resolve_runner_identity_from_asgi_scope(scope, identity_map) == IDENTITY


@pytest.mark.parametrize(
    "scope",
    [
        {},
        {"extensions": {}},
        {"extensions": {"tls": {}}},
        {"extensions": {"tls": {"client_cert_chain": []}}},
        {"extensions": {"tls": {"client_cert_chain": [b"not-text"]}}},
    ],
)
def test_resolve_identity_fails_closed_without_tls_peer_certificate(scope):
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})

    with pytest.raises(RunnerAuthenticationError):
        resolve_runner_identity_from_asgi_scope(scope, identity_map)


def test_resolve_identity_rejects_unapproved_certificate():
    identity_map = RunnerTLSIdentityMap({"0" * 64: IDENTITY})
    scope = {"extensions": {"tls": {"client_cert_chain": [CERTIFICATE]}}}

    with pytest.raises(RunnerAuthenticationError, match="not authorized"):
        resolve_runner_identity_from_asgi_scope(scope, identity_map)


def test_resolve_identity_rejects_malformed_pem_without_echoing_input():
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})
    scope = {"extensions": {"tls": {"client_cert_chain": ["not a certificate"]}}}

    with pytest.raises(RunnerAuthenticationError, match="certificate is invalid"):
        resolve_runner_identity_from_asgi_scope(scope, identity_map)


def test_identity_map_rejects_malformed_fingerprints_and_identities():
    with pytest.raises(ValueError, match="fingerprint"):
        RunnerTLSIdentityMap({"not-a-fingerprint": IDENTITY})
    with pytest.raises(ValueError, match="identity"):
        RunnerTLSIdentityMap({FINGERPRINT: "identity with spaces"})


def test_identity_map_is_immutable_and_bounded():
    source = {FINGERPRINT: IDENTITY}
    identity_map = RunnerTLSIdentityMap(source)
    source[FINGERPRINT] = "changed"

    assert identity_map.resolve(CERTIFICATE) == IDENTITY
    with pytest.raises(ValueError):
        identity_map._identities[FINGERPRINT] = "changed"


def test_resolve_identity_rejects_oversized_pem():
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})
    oversized = "-----BEGIN CERTIFICATE-----" + ("A" * (64 * 1024)) + "-----END CERTIFICATE-----"
    scope = {"extensions": {"tls": {"client_cert_chain": [oversized]}}}

    with pytest.raises(RunnerAuthenticationError, match="certificate is invalid"):
        resolve_runner_identity_from_asgi_scope(scope, identity_map)


def test_resolve_identity_rejects_non_ascii_pem():
    identity_map = RunnerTLSIdentityMap({FINGERPRINT: IDENTITY})
    scope = {"extensions": {"tls": {"client_cert_chain": ["证书"]}}}

    with pytest.raises(RunnerAuthenticationError, match="certificate is invalid"):
        resolve_runner_identity_from_asgi_scope(scope, identity_map)
