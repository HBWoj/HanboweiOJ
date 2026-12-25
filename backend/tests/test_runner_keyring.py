import json

import pytest

from app.runner_gateway_auth import RunnerAuthenticationError
from app.runner_keyring import RunnerKeyring


SECRET_A = "runner-key-current-secret-with-32-bytes-minimum"
SECRET_B = "runner-key-overlap-secret-with-32-bytes-minimum"


def test_keyring_resolves_current_and_overlap_keys_without_exposing_secrets():
    keyring = RunnerKeyring(
        {
            "worker-current": SECRET_A,
            "worker-next": SECRET_B,
        }
    )

    assert keyring.resolve("worker-current") == SECRET_A.encode()
    assert keyring.resolve("worker-next") == SECRET_B.encode()
    assert keyring.key_ids == ("worker-current", "worker-next")
    assert SECRET_A not in repr(keyring.key_ids)


def test_keyring_rejects_unknown_or_revoked_key_identifier():
    keyring = RunnerKeyring({"worker-current": SECRET_A})

    with pytest.raises(RunnerAuthenticationError, match="unknown or inactive"):
        keyring.resolve("worker-revoked")


def test_keyring_json_rejects_duplicate_identifiers():
    with pytest.raises(ValueError, match="duplicate"):
        RunnerKeyring.from_json(
            '{"worker-current":"' + SECRET_A + '","worker-current":"' + SECRET_B + '"}'
        )


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "[]",
        '{"worker-current": 123}',
        '{"worker current":"' + SECRET_A + '"}',
        '{"worker-current":"short"}',
        '{"worker-current":"'
        + SECRET_A
        + '","worker-next":"'
        + SECRET_B
        + '","k3":"'
        + SECRET_A
        + '","k4":"'
        + SECRET_A
        + '","k5":"'
        + SECRET_A
        + '","k6":"'
        + SECRET_A
        + '","k7":"'
        + SECRET_A
        + '","k8":"'
        + SECRET_A
        + '","k9":"'
        + SECRET_A
        + '"}',
    ],
)
def test_keyring_json_rejects_invalid_configuration(raw):
    with pytest.raises(ValueError):
        RunnerKeyring.from_json(raw)


def test_keyring_json_rejects_oversized_configuration():
    with pytest.raises(ValueError, match="16 KiB"):
        RunnerKeyring.from_json(" " * (16 * 1024 + 1))


def test_keyring_json_loads_valid_string_mapping():
    keyring = RunnerKeyring.from_json(json.dumps({"worker-current": SECRET_A}))

    assert keyring.resolve("worker-current") == SECRET_A.encode()


def test_keyring_is_immutable_after_construction():
    keys = {"worker-current": SECRET_A}
    keyring = RunnerKeyring(keys)
    keys["worker-next"] = SECRET_B

    assert keyring.key_ids == ("worker-current",)
    with pytest.raises(TypeError):
        keyring._keys["worker-next"] = SECRET_B.encode()
