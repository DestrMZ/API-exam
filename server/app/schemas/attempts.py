from __future__ import annotations

import datetime as dt
from typing import Literal, Optional

from pydantic import BaseModel

from app.schemas.tickets import QuestionPublic


AttemptMode = Literal["training", "exam"]
AttemptStatus = Literal["in_progress", "finished", "cancelled", "expired"]
AnswerId = Literal["A", "B", "C", "D"]


class AttemptCreateRequest(BaseModel):
    testId: int
    ticketId: int
    mode: AttemptMode


class AttemptAnswerPublic(BaseModel):
    questionId: int
    selectedAnswerId: AnswerId


class AttemptCreateResponse(BaseModel):
    id: int
    testId: int
    ticketId: int
    mode: AttemptMode
    status: AttemptStatus
    startedAt: dt.datetime
    finishedAt: Optional[dt.datetime] = None
    questions: list[QuestionPublic]


class AttemptDetailResponse(AttemptCreateResponse):
    answers: list[AttemptAnswerPublic]


class AttemptAnswerRequest(BaseModel):
    questionId: int
    selectedAnswerId: AnswerId


class ExamAnswerResponse(BaseModel):
    saved: bool


class TrainingAnswerResponse(ExamAnswerResponse):
    isCorrect: bool
    correctAnswerId: AnswerId
    explanation: Optional[str] = None
