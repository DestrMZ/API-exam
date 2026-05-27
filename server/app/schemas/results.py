from __future__ import annotations

import datetime as dt

from pydantic import BaseModel


class AttemptFinishResponse(BaseModel):
    resultId: int
    attemptId: int
    testId: int
    ticketId: int
    score: int
    total: int
    percent: float
    grade: str
    passed: bool
    finishedAt: dt.datetime


class ResultDetailResponse(BaseModel):
    id: int
    attemptId: int
    testId: int
    ticketId: int
    testTitle: str
    ticketNumber: int
    score: int
    total: int
    percent: float
    grade: str
    passed: bool
    startedAt: dt.datetime
    finishedAt: dt.datetime


class ResultListItem(BaseModel):
    id: int
    attemptId: int
    testId: int
    ticketId: int
    testTitle: str
    ticketNumber: int
    score: int
    total: int
    percent: float
    grade: str
    passed: bool
    finishedAt: dt.datetime
