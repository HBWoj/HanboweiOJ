"""Resolve Runner identity only from a TLS-validated ASGI peer certificate.

The ASGI server must perform certificate-chain validation during the TLS
handshake and expose the peer chain through the standardized TLS extension.
This module adds an exact leaf-certificate fingerprint allowlist; it does not
perform TLS validation or trust request-controlled identity values.
"""

from __future__ import annotations

import hashlib
import re
import ssl
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

from app.runner_gateway_auth import RunnerAuthenticationError

_FINGERPRINT_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_IDENTITY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")
_MAX_IDENTITIES = 128
_MAX_PEER_CERTIFICATE_PEM_BYTES = 64 * 1024


class RunnerTLSIdentityMap:
    """Immutable allowlist mapping leaf certificate SHA-256 to Runner identity."""

    def __init__(self, fingerprint_to_identity: Mapping[str, str]) -> None:
        if (
            not isinstance(fingerprint_to_identity, Mapping)
            or not fingerprint_to_identity
            or len(fingerprint_to_identity) > _MAX_IDENTITIES
        ):
            raise ValueError("Runner TLS identity map must contain 1 to 128 entries")

        normalized: dict[str, str] = {}
        for fingerprint, identity in fingerprint_to_identity.items():
            if (
                not isinstance(fingerprint, str)
                or not _FINGERPRINT_PATTERN.fullmatch(fingerprint)
            ):
                raise ValueError("Runner TLS identity map contains an invalid fingerprint")
            if not isinstance(identity, str) or not _IDENTITY_PATTERN.fullmatch(identity):
                raise ValueError("Runner TLS identity map contains an invalid identity")
            if fingerprint in normalized:
                raise ValueError("Runner TLS identity map contains duplicate fingerprints")
            normalized[fingerprint] = identity

        self._identities = MappingProxyType(normalized)

    def resolve(self, leaf_certificate_pem: str) -> str:
        """Resolve the exact PEM leaf certificate; never include certificate bytes in errors."""
        if not isinstance(leaf_certificate_pem, str) or not leaf_certificate_pem:
            raise RunnerAuthenticationError("Runner TLS peer certificate is invalid")
        try:
            encoded = leaf_certificate_pem.encode("ascii")
        except UnicodeEncodeError as exc:
            raise RunnerAuthenticationError("Runner TLS peer certificate is invalid") from exc
        normalized_pem = leaf_certificate_pem.strip()
        if (
            len(encoded) > _MAX_PEER_CERTIFICATE_PEM_BYTES
            or not normalized_pem.startswith("-----BEGIN CERTIFICATE-----")
            or not normalized_pem.endswith("-----END CERTIFICATE-----")
        ):
            raise RunnerAuthenticationError("Runner TLS peer certificate is invalid")
        try:
            der = ssl.PEM_cert_to_DER_cert(normalized_pem)
        except (ValueError, ssl.SSLError) as exc:
            raise RunnerAuthenticationError("Runner TLS peer certificate is invalid") from exc
        fingerprint = hashlib.sha256(der).hexdigest()
        identity = self._identities.get(fingerprint)
        if identity is None:
            raise RunnerAuthenticationError("Runner TLS peer identity is not authorized")
        return identity


def resolve_runner_identity_from_asgi_scope(
    scope: Mapping[str, Any],
    identity_map: RunnerTLSIdentityMap,
) -> str:
    """Extract an allowlisted identity from the ASGI TLS extension's peer leaf cert.

    Certificate-chain trust, expiry and revocation must already have been enforced
    by the TLS-terminating ASGI server before this scope reaches application code.
    """
    if not isinstance(scope, Mapping) or not isinstance(identity_map, RunnerTLSIdentityMap):
        raise RunnerAuthenticationError("Runner TLS peer identity is unavailable")

    extensions = scope.get("extensions")
    if not isinstance(extensions, Mapping):
        raise RunnerAuthenticationError("Runner TLS peer identity is unavailable")
    tls_extension = extensions.get("tls")
    if not isinstance(tls_extension, Mapping):
        raise RunnerAuthenticationError("Runner TLS peer identity is unavailable")

    certificate_chain = tls_extension.get("client_cert_chain")
    if (
        not isinstance(certificate_chain, (list, tuple))
        or not certificate_chain
        or not isinstance(certificate_chain[0], str)
    ):
        raise RunnerAuthenticationError("Runner TLS peer certificate is unavailable")

    return identity_map.resolve(certificate_chain[0])
