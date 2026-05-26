from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_api_user
from app.core.errors import ApiError, ERROR_RESPONSES
from app.database import get_db
from app.models import User
from app.schemas.auth import LoginRequest, LoginResponse, UserResponse
from app.schemas.common import SuccessResponse
from app.services.auth_service import authenticate_user, user_to_response

router = APIRouter(prefix="/auth", tags=["auth"], responses=ERROR_RESPONSES)


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> LoginResponse:
    user = authenticate_user(db, payload.login, payload.password)
    if user is None:
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            "Неверный логин или пароль",
            "INVALID_CREDENTIALS",
        )
    request.session["user_id"] = user.id
    return LoginResponse(user=user_to_response(user))


@router.get("/me", response_model=UserResponse)
def me(user: Annotated[User, Depends(get_current_api_user)]) -> UserResponse:
    return user_to_response(user)


@router.post("/logout", response_model=SuccessResponse)
def logout(request: Request) -> SuccessResponse:
    request.session.clear()
    return SuccessResponse(success=True)
