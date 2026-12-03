"""HTTP endpoints for browser-based authentication.

Authentication endpoints fail closed when required secrets or infrastructure are
not configured. Session tokens are only issued in HttpOnly cookies.
"""

import os
from collections.abc import Generator
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy.orm import Session

from app.cookies import (
    CookiePolicy,
    csrf_cookie_options,
    delete_cookie_options,
    session_cookie_options,
)
from app.db import get_db
from app.login import login_user
from app.models import User
from app.passwords import hash_password, verify_password
from app.security import create_csrf_token, validate_request_origin, verify_csrf_token
from app.sessions import resolve_session, revoke_all_sessions, revoke_session

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


class LoginRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]{3,32}$",
    )
    password: str = Field(min_length=1, max_length=1024)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=1024)
    new_password: str = Field(min_length=12, max_length=1024)


class UserResponse(BaseModel):
    id: str
    username: str
    display_name: str
    role: str


def _required_secret(name: str) -> str:
    value = os.getenv(name, "")
    if len(value.encode("utf-8")) < 32 or value.startswith("REPLACE_"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        )
    return value


def _positive_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        ) from exc
    if value < 1:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        )
    return value


def _cookie_policy() -> CookiePolicy:
    secure_value = os.getenv("SESSION_COOKIE_SECURE", "false").lower()
    if secure_value not in {"true", "false"}:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        )
    try:
        return CookiePolicy(
            secure=secure_value == "true",
            same_site=os.getenv("SESSION_COOKIE_SAMESITE", "lax").lower(),
            session_max_age_seconds=_positive_int("SESSION_MAX_AGE_SECONDS", 8 * 60 * 60),
        )
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        ) from exc


def _allowed_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:3000")
    origins = [item.strip() for item in raw.split(",") if item.strip()]
    if not origins or "*" in origins:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        )
    return origins


def _require_origin_and_csrf(request: Request) -> None:
    if not validate_request_origin(request.headers.get("origin"), _allowed_origins()):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Request rejected.")
    csrf_cookie = request.cookies.get("hbw_csrf") or request.cookies.get("__Host-hbw_csrf")
    if not verify_csrf_token(
        csrf_cookie,
        request.headers.get("x-csrf-token"),
        _required_secret("CSRF_SECRET"),
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Request rejected.")


def _redis_client() -> Generator[Redis, None, None]:
    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not configured.",
        )
    client = Redis.from_url(redis_url, decode_responses=True)
    try:
        yield client
    finally:
        client.close()


def _current_user(request: Request, db: Session) -> User:
    policy = _cookie_policy()
    cookie_name = session_cookie_options(policy)["key"]
    token = request.cookies.get(cookie_name)
    user = resolve_session(db, token) if token else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    return user


def _user_response(user: User) -> UserResponse:
    role = user.role.value if hasattr(user.role, "value") else str(user.role)
    return UserResponse(
        id=str(user.id),
        username=user.username,
        display_name=user.display_name,
        role=role,
    )


@router.get("/csrf")
def issue_csrf_token(response: Response) -> dict[str, str]:
    """Issue a signed double-submit token before login or other state changes."""
    policy = _cookie_policy()
    token = create_csrf_token(_required_secret("CSRF_SECRET"))
    options = csrf_cookie_options(policy, max_age_seconds=policy.session_max_age_seconds)
    response.set_cookie(value=token, **options)
    return {"csrf_token": token}


@router.post("/login", response_model=UserResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    redis_client: Annotated[Redis, Depends(_redis_client)],
) -> UserResponse:
    _require_origin_and_csrf(request)
    client_ip = request.client.host if request.client is not None else ""
    if not client_ip:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request rejected.")

    policy = _cookie_policy()
    try:
        result = login_user(
            db,
            redis_client,
            username=payload.username,
            password=payload.password,
            client_ip=client_ip,
            rate_limit_secret=_required_secret("RATE_LIMIT_SECRET"),
            per_username_limit=_positive_int("LOGIN_USERNAME_LIMIT", 5),
            per_ip_limit=_positive_int("LOGIN_IP_LIMIT", 20),
            rate_limit_window_seconds=_positive_int("LOGIN_RATE_WINDOW_SECONDS", 300),
            session_lifetime=timedelta(seconds=policy.session_max_age_seconds),
        )
        if result.rate_limited:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Login temporarily unavailable.",
            )
        if not result.authenticated or result.user is None or result.session_token is None:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
            )

        db.commit()
        response.set_cookie(
            value=result.session_token,
            **session_cookie_options(policy),
        )
        return _user_response(result.user)
    except RedisError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable.",
        ) from exc
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    _require_origin_and_csrf(request)
    policy = _cookie_policy()
    cookie_name = session_cookie_options(policy)["key"]
    token = request.cookies.get(cookie_name)
    if token:
        revoke_session(db, token)
        db.commit()

    response.delete_cookie(**delete_cookie_options(policy))
    csrf_name = csrf_cookie_options(policy, max_age_seconds=1)["key"]
    response.delete_cookie(
        key=csrf_name,
        path=policy.path,
        domain=None,
        secure=policy.secure,
        httponly=False,
        samesite=policy.same_site,
    )
    return response


@router.post("/password")
def change_password(
    payload: PasswordChangeRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str | bool]:
    """Change the current password and revoke all existing browser sessions."""
    _require_origin_and_csrf(request)
    user = _current_user(request, db)
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )

    user.password_hash = hash_password(payload.new_password)
    revoke_all_sessions(db, user.id)
    db.commit()
    response.delete_cookie(**delete_cookie_options(_cookie_policy()))
    return {"status": "password_changed", "reauthentication_required": True}


@router.get("/me", response_model=UserResponse)
def current_user(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> UserResponse:
    return _user_response(_current_user(request, db))
