"""Protected endpoints for provisioning internal student and teacher accounts."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts import create_account
from app.auth_routes import _require_origin_and_csrf
from app.authorization import require_roles
from app.db import get_db
from app.models import User

router = APIRouter(tags=["account administration"])


class AccountCreateRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]{3,32}$",
    )
    display_name: str = Field(min_length=1, max_length=100)
    initial_password: str = Field(min_length=12, max_length=1024)


class AccountResponse(BaseModel):
    id: UUID
    username: str
    display_name: str
    role: str


def _response(user: User) -> AccountResponse:
    return AccountResponse(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        role=user.role,
    )


def _provision(
    payload: AccountCreateRequest,
    *,
    role: str,
    db: Session,
) -> AccountResponse:
    try:
        user = create_account(
            db,
            username=payload.username,
            display_name=payload.display_name,
            password=payload.initial_password,
            role=role,
        )
        db.commit()
        return _response(user)
    except ValueError as exc:
        db.rollback()
        message = str(exc)
        code = (
            status.HTTP_409_CONFLICT
            if "already in use" in message
            else status.HTTP_422_UNPROCESSABLE_ENTITY
        )
        raise HTTPException(status_code=code, detail=message) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already in use.",
        ) from exc
    except Exception:
        db.rollback()
        raise


@router.post(
    "/api/v1/admin/teachers",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_teacher(
    payload: AccountCreateRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(require_roles("admin"))],
) -> AccountResponse:
    _require_origin_and_csrf(request)
    return _provision(payload, role="teacher", db=db)


@router.post(
    "/api/v1/teacher/students",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_student(
    payload: AccountCreateRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    _teacher: Annotated[User, Depends(require_roles("admin", "teacher"))],
) -> AccountResponse:
    _require_origin_and_csrf(request)
    return _provision(payload, role="student", db=db)
