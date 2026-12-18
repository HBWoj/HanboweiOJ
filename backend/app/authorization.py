"""Role-based authorization dependencies for protected API routes."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.auth_routes import _current_user
from app.db import get_db
from app.models import User


def get_authenticated_user(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Resolve the request's active server-side session."""
    return _current_user(request, db)


def require_roles(*allowed_roles: str):
    """Build a dependency that permits only the listed account roles."""
    if not allowed_roles or any(
        role not in {"admin", "teacher", "student"} for role in allowed_roles
    ):
        raise ValueError("At least one valid role is required.")

    def check_role(
        user: Annotated[User, Depends(get_authenticated_user)],
    ) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )
        return user

    return check_role
