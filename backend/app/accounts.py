"""Internal account provisioning service."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.passwords import hash_password
from app.username import normalize_username


def create_account(
    db: Session,
    *,
    username: str,
    display_name: str,
    password: str,
    role: str,
) -> User:
    """Create an internal account; transaction commit remains caller-owned."""
    canonical_username = normalize_username(username)
    if role not in {"admin", "teacher", "student"}:
        raise ValueError("Unsupported account role.")
    if not isinstance(display_name, str) or not display_name.strip():
        raise ValueError("Display name must not be empty.")
    if len(display_name) > 100:
        raise ValueError("Display name is too long.")
    if not isinstance(password, str) or len(password) < 12:
        raise ValueError("Initial password must contain at least 12 characters.")

    existing = db.scalar(select(User.id).where(User.username == canonical_username))
    if existing is not None:
        raise ValueError("Username is already in use.")

    user = User(
        username=canonical_username,
        display_name=display_name.strip(),
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user
