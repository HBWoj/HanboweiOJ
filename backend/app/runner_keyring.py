"""Strict in-memory keyring for a separately deployed Runner gateway.

This module only resolves provisioned credentials. It does not load secrets from
an untrusted request, expose an HTTP endpoint, or execute submitted code.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from types import MappingProxyType

from app.runner_gateway_auth import RunnerAuthenticationError

_KEY_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_MAX_KEYS = 8


class RunnerKeyring:
    """Immutable bounded set of active Runner HMAC keys indexed by key ID."""

    def __init__(self, keys: Mapping[str, str]) -> None:
        if not isinstance(keys, Mapping) or not keys or len(keys) > _MAX_KEYS:
            raise ValueError("Runner keyring must contain between 1 and 8 keys")

        normalized: dict[str, bytes] = {}
        for key_id, secret in keys.items():
            if not isinstance(key_id, str) or not _KEY_ID_PATTERN.fullmatch(key_id):
                raise ValueError("Runner keyring contains an invalid key identifier")
            if not isinstance(secret, str) or len(secret.encode("utf-8")) < 32:
                raise ValueError(f"Runner key {key_id} must contain at least 32 UTF-8 bytes")
            normalized[key_id] = secret.encode("utf-8")

        self._keys = MappingProxyType(normalized)

    @classmethod
    def from_json(cls, raw: str) -> RunnerKeyring:
        """Parse a JSON object while rejecting duplicate keys and non-string values."""
        if not isinstance(raw, str) or not raw:
            raise ValueError("Runner keyring JSON is required")
        if len(raw.encode("utf-8")) > 16 * 1024:
            raise ValueError("Runner keyring JSON exceeds the 16 KiB limit")

        def reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("Runner keyring contains duplicate identifiers")
                result[key] = value
            return result

        try:
            parsed = json.loads(raw, object_pairs_hook=reject_duplicates)
        except json.JSONDecodeError as exc:
            raise ValueError("Runner keyring JSON is invalid") from exc
        if not isinstance(parsed, dict) or any(
            not isinstance(key, str) or not isinstance(value, str)
            for key, value in parsed.items()
        ):
            raise ValueError("Runner keyring must be a JSON object of string credentials")
        return cls(parsed)

    @property
    def key_ids(self) -> tuple[str, ...]:
        """Return identifiers only; never expose secret material."""
        return tuple(sorted(self._keys))

    def resolve(self, key_id: str) -> bytes:
        """Resolve one active key; unknown/revoked identifiers fail closed."""
        if not isinstance(key_id, str) or not _KEY_ID_PATTERN.fullmatch(key_id):
            raise RunnerAuthenticationError("Runner key identifier is invalid")
        secret = self._keys.get(key_id)
        if secret is None:
            raise RunnerAuthenticationError("Runner key identifier is unknown or inactive")
        return secret
