import json
import os

import pytest

from app.runner_keyring import RunnerKeyring
from app.runner_keyring_file import RunnerKeyringProvider, load_runner_keyring_file

SECRET_A = "runner-key-current-secret-with-32-bytes-minimum"
SECRET_B = "runner-key-next-secret-with-32-bytes-minimum"


def write_keyring(path, mapping):
    path.write_text(json.dumps(mapping), encoding="utf-8")
    path.chmod(0o600)
    return path


def test_load_keyring_file_accepts_private_regular_file(tmp_path):
    path = write_keyring(tmp_path / "runner-keys.json", {"current": SECRET_A})

    keyring = load_runner_keyring_file(path)

    assert keyring.key_ids == ("current",)
    assert keyring.resolve("current") == SECRET_A.encode()


@pytest.mark.skipif(os.name != "posix", reason="POSIX permission semantics")
def test_load_keyring_file_rejects_group_or_world_permissions(tmp_path):
    path = write_keyring(tmp_path / "runner-keys.json", {"current": SECRET_A})
    path.chmod(0o640)

    with pytest.raises(ValueError, match="permissions"):
        load_runner_keyring_file(path)


@pytest.mark.skipif(not hasattr(os, "O_NOFOLLOW"), reason="O_NOFOLLOW is unavailable")
def test_load_keyring_file_rejects_symlink(tmp_path):
    target = write_keyring(tmp_path / "target.json", {"current": SECRET_A})
    link = tmp_path / "link.json"
    link.symlink_to(target)

    with pytest.raises(ValueError, match="opened safely"):
        load_runner_keyring_file(link)


def test_load_keyring_file_rejects_non_regular_file(tmp_path):
    with pytest.raises(ValueError, match="regular file"):
        load_runner_keyring_file(tmp_path)


def test_load_keyring_file_rejects_invalid_utf8_without_echoing_secret(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_bytes(b"\xff")
    path.chmod(0o600)

    with pytest.raises(ValueError, match="UTF-8"):
        load_runner_keyring_file(path)


def test_provider_swaps_only_after_valid_replacement(tmp_path):
    original = RunnerKeyring({"current": SECRET_A})
    provider = RunnerKeyringProvider(original)
    path = write_keyring(tmp_path / "runner-keys.json", {"next": SECRET_B})

    assert provider.reload_file(path) == ("next",)
    assert provider.snapshot().resolve("next") == SECRET_B.encode()

    path.write_text('{"broken":', encoding="utf-8")
    path.chmod(0o600)
    with pytest.raises(ValueError):
        provider.reload_file(path)

    assert provider.snapshot().key_ids == ("next",)


def test_load_keyring_file_enforces_size_bound(tmp_path):
    path = tmp_path / "oversized.json"
    path.write_bytes(b" " * (16 * 1024 + 1))
    path.chmod(0o600)

    with pytest.raises(ValueError, match="size"):
        load_runner_keyring_file(path)


@pytest.mark.skipif(os.name != "posix", reason="POSIX owner UID semantics")
def test_load_keyring_file_can_pin_expected_owner_uid(tmp_path):
    path = write_keyring(tmp_path / "runner-keys.json", {"current": SECRET_A})

    with pytest.raises(ValueError, match="owner"):
        load_runner_keyring_file(path, expected_owner_uid=os.getuid() + 1)

    keyring = load_runner_keyring_file(path, expected_owner_uid=os.getuid())
    assert keyring.key_ids == ("current",)


def test_load_keyring_file_rejects_invalid_expected_owner_uid(tmp_path):
    path = write_keyring(tmp_path / "runner-keys.json", {"current": SECRET_A})

    with pytest.raises(ValueError, match="owner UID"):
        load_runner_keyring_file(path, expected_owner_uid=True)
