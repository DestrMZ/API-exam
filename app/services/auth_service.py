from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models import User
from app.schemas.auth import UserResponse


def user_to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        username=user.username,
        fullName=user.full_name,
        role=user.role,
    )


def authenticate_user(db: Session, login: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.username == login.strip()).one_or_none()
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
