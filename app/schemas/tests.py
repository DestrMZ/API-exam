from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class TestListItem(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    ticketsCount: int
    isReady: bool


class TestDetail(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    ticketsCount: int
    questionsPerTicket: int
    isReady: bool
