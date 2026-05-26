from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_api_user
from app.core.errors import ERROR_RESPONSES
from app.database import get_db
from app.models import User
from app.schemas.results import ResultDetailResponse, ResultListItem
from app.services import results_service

router = APIRouter(prefix="/results", tags=["results"], responses=ERROR_RESPONSES)


@router.get("", response_model=list[ResultListItem])
def list_results(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> list[ResultListItem]:
    return results_service.list_results(db, user)


@router.get("/{resultId}", response_model=ResultDetailResponse)
def get_result(
    resultId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> ResultDetailResponse:
    return results_service.get_result(db, user, resultId)
