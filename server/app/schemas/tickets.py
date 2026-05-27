from __future__ import annotations

from pydantic import BaseModel


class TicketListItem(BaseModel):
    id: int
    testId: int
    number: int
    questionsCount: int
    isComplete: bool


class AnswerOption(BaseModel):
    id: str
    text: str


class QuestionPublic(BaseModel):
    id: int
    position: int
    text: str
    answers: list[AnswerOption]


class TicketDetail(BaseModel):
    id: int
    testId: int
    number: int
    questions: list[QuestionPublic]
