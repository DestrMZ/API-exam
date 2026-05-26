from __future__ import annotations

from typing import Annotated, Union

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_api_user
from app.core.errors import ERROR_RESPONSES
from app.database import get_db
from app.models import User
from app.schemas.attempts import (
    AttemptAnswerRequest,
    AttemptCreateRequest,
    AttemptCreateResponse,
    AttemptDetailResponse,
    ExamAnswerResponse,
    TrainingAnswerResponse,
)
from app.schemas.results import AttemptFinishResponse
from app.services import attempts_service

router = APIRouter(prefix="/attempts", tags=["attempts"], responses=ERROR_RESPONSES)


@router.post("", response_model=AttemptCreateResponse, status_code=status.HTTP_201_CREATED)
def create_attempt(
    payload: AttemptCreateRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> AttemptCreateResponse:
    return attempts_service.create_attempt(db, user, payload)


@router.get("/{attemptId}", response_model=AttemptDetailResponse)
def get_attempt(
    attemptId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> AttemptDetailResponse:
    return attempts_service.get_attempt(db, user, attemptId)


@router.post("/{attemptId}/answers", response_model=Union[TrainingAnswerResponse, ExamAnswerResponse])
def save_answer(
    attemptId: int,
    payload: AttemptAnswerRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> Union[TrainingAnswerResponse, ExamAnswerResponse]:
    return attempts_service.save_answer(db, user, attemptId, payload)


@router.post("/{attemptId}/finish", response_model=AttemptFinishResponse)
def finish_attempt(
    attemptId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> AttemptFinishResponse:
    return attempts_service.finish_attempt(db, user, attemptId)
