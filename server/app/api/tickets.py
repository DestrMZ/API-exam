from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_api_user
from app.core.errors import ERROR_RESPONSES
from app.database import get_db
from app.models import User
from app.schemas.tickets import TicketDetail
from app.services import tests_service

router = APIRouter(prefix="/tickets", tags=["tickets"], responses=ERROR_RESPONSES)


@router.get("/{ticketId}", response_model=TicketDetail)
def get_ticket(
    ticketId: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_api_user)],
) -> TicketDetail:
    return tests_service.get_ticket_detail(db, ticketId)
