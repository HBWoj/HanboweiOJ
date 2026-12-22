"""Application service composing login throttling, credential checks, and sessions.

The HTTP layer must keep failure responses generic, derive client_ip only from
the trusted ASGI connection/proxy configuration, and commit the DB transaction
only after this service returns a successful result.
"""

from dataclasses import dataclass
from datetime import timedelta

from redis import Redis
from sqlalchemy.orm import Session

from app.auth import authenticate_user
from app.models import User
from app.rate_limits import consume_login_rate_limit
from app.sessions import create_session


@dataclass(frozen=True)
class LoginResult:
    """Internal login outcome; do not serialize this object directly to clients."""

    user: User | None
    session_token: str | None
    retry_after_seconds: int

    @property
    def authenticated(self) -> bool:
        return self.user is not None and self.session_token is not None

    @property
    def rate_limited(self) -> bool:
        return self.retry_after_seconds > 0


def login_user(
    db: Session,
    redis_client: Redis,
    *,
    username: str,
    password: str,
    client_ip: str,
    rate_limit_secret: str | bytes,
    per_username_limit: int,
    per_ip_limit: int,
    rate_limit_window_seconds: int,
    session_lifetime: timedelta,
) -> LoginResult:
    """Apply both rate limits before checking credentials and creating a session.

    Redis failures deliberately propagate. The caller owns the SQL transaction:
    commit only for authenticated results, and roll back on unexpected errors.
    """
    decision = consume_login_rate_limit(
        redis_client,
        secret=rate_limit_secret,
        username=username,
        client_ip=client_ip,
        per_username_limit=per_username_limit,
        per_ip_limit=per_ip_limit,
        window_seconds=rate_limit_window_seconds,
    )
    if not decision.allowed:
        return LoginResult(
            user=None,
            session_token=None,
            retry_after_seconds=decision.retry_after_seconds,
        )

    user = authenticate_user(db, username, password)
    if user is None:
        return LoginResult(user=None, session_token=None, retry_after_seconds=0)

    raw_token, _record = create_session(db, user.id, session_lifetime)
    return LoginResult(user=user, session_token=raw_token, retry_after_seconds=0)
