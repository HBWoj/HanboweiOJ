import pytest

from app.cookies import (
    CookiePolicy,
    csrf_cookie_options,
    delete_cookie_options,
    session_cookie_options,
)


def test_production_session_cookie_uses_host_prefix_and_secure_attributes() -> None:
    options = session_cookie_options(CookiePolicy(secure=True))

    assert options == {
        "key": "__Host-hbw_session",
        "httponly": True,
        "secure": True,
        "samesite": "lax",
        "path": "/",
        "domain": None,
        "max_age": 8 * 60 * 60,
    }


def test_development_session_cookie_does_not_use_host_prefix() -> None:
    options = session_cookie_options(CookiePolicy(secure=False))

    assert options["key"] == "hbw_session"
    assert options["secure"] is False
    assert options["httponly"] is True


def test_csrf_cookie_is_readable_but_not_an_authentication_cookie() -> None:
    options = csrf_cookie_options(
        CookiePolicy(secure=True, same_site="strict"),
        max_age_seconds=900,
    )

    assert options["key"] == "__Host-hbw_csrf"
    assert options["httponly"] is False
    assert options["secure"] is True
    assert options["samesite"] == "strict"
    assert options["max_age"] == 900


def test_same_site_none_requires_secure() -> None:
    with pytest.raises(ValueError, match="SameSite=None"):
        CookiePolicy(secure=False, same_site="none")


@pytest.mark.parametrize("same_site", ["invalid", "None", ""])
def test_cookie_policy_rejects_unknown_same_site(same_site: str) -> None:
    with pytest.raises(ValueError, match="same_site"):
        CookiePolicy(secure=True, same_site=same_site)  # type: ignore[arg-type]


def test_cookie_policy_requires_host_only_root_path() -> None:
    with pytest.raises(ValueError, match="Path"):
        CookiePolicy(secure=True, path="/api")

    with pytest.raises(ValueError, match="domain must be None"):
        CookiePolicy(secure=True, domain="example.test")


@pytest.mark.parametrize("max_age", [0, -1, True, 1.5])
def test_cookie_policy_rejects_invalid_session_lifetime(max_age: int) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        CookiePolicy(secure=True, session_max_age_seconds=max_age)


@pytest.mark.parametrize("max_age", [0, -1, True, 1.5])
def test_csrf_cookie_rejects_invalid_lifetime(max_age: int) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        csrf_cookie_options(CookiePolicy(secure=True), max_age_seconds=max_age)


def test_deleting_session_cookie_uses_matching_scope_and_security_attributes() -> None:
    policy = CookiePolicy(secure=True, same_site="strict")

    assert delete_cookie_options(policy) == {
        "key": "__Host-hbw_session",
        "path": "/",
        "domain": None,
        "secure": True,
        "httponly": True,
        "samesite": "strict",
    }


def test_cookie_helpers_require_policy_instance() -> None:
    with pytest.raises(TypeError, match="CookiePolicy"):
        session_cookie_options(None)  # type: ignore[arg-type]

    with pytest.raises(TypeError, match="CookiePolicy"):
        csrf_cookie_options(None, max_age_seconds=60)  # type: ignore[arg-type]
