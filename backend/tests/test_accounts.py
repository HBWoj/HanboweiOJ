import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.accounts import create_account
from app.db import Base
from app.models import User
from app.passwords import verify_password


@pytest.fixture
def db_session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def test_create_account_normalizes_username_and_hashes_initial_password(db_session):
    user = create_account(
        db_session,
        username="Student_001",
        display_name="Student One",
        password="A safe initial password",
        role="student",
    )

    assert user.username == "student_001"
    assert user.role == "student"
    assert user.is_active is True
    assert user.password_hash != "A safe initial password"
    assert verify_password("A safe initial password", user.password_hash) is True
    assert db_session.scalar(select(User).where(User.username == "student_001")) is user


def test_create_account_rejects_duplicate_username(db_session):
    create_account(
        db_session,
        username="student001",
        display_name="First Student",
        password="A safe initial password",
        role="student",
    )

    with pytest.raises(ValueError, match="already in use"):
        create_account(
            db_session,
            username="STUDENT001",
            display_name="Second Student",
            password="Another safe initial password",
            role="student",
        )


@pytest.mark.parametrize(
    ("password", "role", "display_name"),
    [
        ("short", "student", "Student"),
        ("A safe initial password", "superuser", "Student"),
        ("A safe initial password", "student", " "),
    ],
)
def test_create_account_rejects_invalid_account_data(
    db_session,
    password,
    role,
    display_name,
):
    with pytest.raises(ValueError):
        create_account(
            db_session,
            username="student001",
            display_name=display_name,
            password=password,
            role=role,
        )
