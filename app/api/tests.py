from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_api_user
from app.core.errors import ERROR_RESPONSES
from app.database import get_db
from app.models import User
from app.schemas.tests import TestDetail, TestListItem
from app.schemas.tickets import TicketListItem
from app.services import tests_service

router = APIRouter(prefix="/tests", tags=["tests"], responses=ERROR_RESPONSES)


@router.get("", response_model=list[TestListItem])
def list_tests(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> list[TestListItem]:
    return tests_service.list_tests(db)


@router.get("/{testId}", response_model=TestDetail)
def get_test(
    testId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> TestDetail:
    return tests_service.get_test_detail(db, testId)


@router.get("/{testId}/tickets", response_model=list[TicketListItem])
def list_tickets(
    testId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> list[TicketListItem]:
    return tests_service.list_tickets(db, testId)
