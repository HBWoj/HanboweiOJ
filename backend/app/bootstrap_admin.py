"""One-time command to create the first administrator account.

Run from the backend directory with the application environment configured:
    python -m app.bootstrap_admin

The password is read interactively and is never accepted as a command-line
argument, printed, or logged.
"""

from getpass import getpass

from sqlalchemy import select

from app.db import SessionLocal
from app.models import User, UserRole
from app.passwords import hash_password
from app.username import normalize_username


def main() -> int:
    username = normalize_username(input("Admin username: "))
    display_name = input("Admin display name: ").strip()
    if not display_name or len(display_name) > 100:
        print("Display name must contain 1 to 100 characters.")
        return 1

    password = getpass("Admin password (at least 12 characters): ")
    confirmation = getpass("Confirm admin password: ")
    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return 1
    if password != confirmation:
        print("Passwords do not match.")
        return 1

    with SessionLocal() as db:
        existing_admin = db.scalar(
            select(User.id).where(User.role == UserRole.ADMIN.value)
        )
        if existing_admin is not None:
            print("An administrator already exists; bootstrap is disabled.")
            return 1

        existing_user = db.scalar(select(User.id).where(User.username == username))
        if existing_user is not None:
            print("That username is already in use.")
            return 1

        db.add(
            User(
                username=username,
                display_name=display_name,
                password_hash=hash_password(password),
                role=UserRole.ADMIN.value,
                is_active=True,
            )
        )
        db.commit()

    print("Administrator account created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
