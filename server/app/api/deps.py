from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request, status
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.database import get_db
from app.models import User


def get_current_api_user(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    user_id = request.session.get("user_id")
    if not user_id:
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            "Пользователь не авторизован",
            "AUTH_REQUIRED",
        )
    user = db.get(User, int(user_id))
    if user is None:
        request.session.clear()
        raise ApiError(
            status.HTTP_401_UNAUTHORIZED,
            "Пользователь не авторизован",
            "AUTH_REQUIRED",
        )
    return user
