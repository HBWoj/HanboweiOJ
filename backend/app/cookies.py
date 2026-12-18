"""Safe cookie option builders for browser session and CSRF tokens.

These helpers do not set cookies themselves. HTTP routes must use the returned
options consistently and must only enable the production __Host- cookie name
when HTTPS is guaranteed by the deployment.
"""

from dataclasses import dataclass
from typing import Literal

SameSite = Literal["lax", "strict", "none"]


@dataclass(frozen=True)
class CookiePolicy:
    """Deployment-specific browser cookie policy."""

    secure: bool
    same_site: SameSite = "lax"
    path: str = "/"
    domain: str | None = None
    session_max_age_seconds: int = 60 * 60 * 8

    def __post_init__(self) -> None:
        if not isinstance(self.secure, bool):
            raise TypeError("secure must be a boolean.")
        if self.same_site not in {"lax", "strict", "none"}:
            raise ValueError("same_site must be lax, strict, or none.")
        if self.same_site == "none" and not self.secure:
            raise ValueError("SameSite=None cookies must also set Secure.")
        if self.path != "/":
            raise ValueError("Session cookies must use Path=/.")
        if self.domain is not None:
            raise ValueError("Host-only cookies are required; domain must be None.")
        if (
            isinstance(self.session_max_age_seconds, bool)
            or not isinstance(self.session_max_age_seconds, int)
            or self.session_max_age_seconds < 1
        ):
            raise ValueError("session_max_age_seconds must be a positive integer.")


def session_cookie_options(policy: CookiePolicy) -> dict[str, object]:
    """Return options for an opaque session token stored in an HttpOnly cookie."""
    if not isinstance(policy, CookiePolicy):
        raise TypeError("policy must be a CookiePolicy instance.")
    return {
        "key": "__Host-hbw_session" if policy.secure else "hbw_session",
        "httponly": True,
        "secure": policy.secure,
        "samesite": policy.same_site,
        "path": policy.path,
        "domain": None,
        "max_age": policy.session_max_age_seconds,
    }


def csrf_cookie_options(policy: CookiePolicy, *, max_age_seconds: int) -> dict[str, object]:
    """Return options for the readable CSRF double-submit cookie.

    The CSRF value is not an authentication credential. Browser JavaScript must
    be able to read it and copy it into the request header; the session token
    remains HttpOnly and is never exposed to JavaScript.
    """
    if not isinstance(policy, CookiePolicy):
        raise TypeError("policy must be a CookiePolicy instance.")
    if (
        isinstance(max_age_seconds, bool)
        or not isinstance(max_age_seconds, int)
        or max_age_seconds < 1
    ):
        raise ValueError("max_age_seconds must be a positive integer.")
    return {
        "key": "__Host-hbw_csrf" if policy.secure else "hbw_csrf",
        "httponly": False,
        "secure": policy.secure,
        "samesite": policy.same_site,
        "path": policy.path,
        "domain": None,
        "max_age": max_age_seconds,
    }


def delete_cookie_options(policy: CookiePolicy) -> dict[str, object]:
    """Return matching attributes for deleting the session cookie."""
    if not isinstance(policy, CookiePolicy):
        raise TypeError("policy must be a CookiePolicy instance.")
    return {
        "key": session_cookie_options(policy)["key"],
        "path": policy.path,
        "domain": None,
        "secure": policy.secure,
        "httponly": True,
        "samesite": policy.same_site,
    }
