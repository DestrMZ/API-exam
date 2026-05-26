from __future__ import annotations

from fastapi import status
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.models import Attempt, Result, Test, Ticket, User
from app.schemas.results import ResultDetailResponse, ResultListItem


def _result_query(db: Session):
    return db.query(Result).options(
        selectinload(Result.attempt),
        selectinload(Result.test),
        selectinload(Result.ticket),
    )


def get_result_for_user(db: Session, user: User, result_id: int) -> Result:
    result = _result_query(db).filter(Result.id == result_id).one_or_none()
    if result is None or result.user_id != user.id:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Результат не найден", "NOT_FOUND")
    return result


def _ticket_number(result: Result) -> int:
    return result.ticket.position if result.ticket is not None else 0


def result_to_detail(result: Result) -> ResultDetailResponse:
    finished_at = result.attempt.finished_at or result.created_at
    return ResultDetailResponse(
        id=result.id,
        attemptId=result.attempt_id,
        testId=result.test_id,
        ticketId=result.ticket_id or 0,
        testTitle=result.test.title,
        ticketNumber=_ticket_number(result),
        score=result.score,
        total=result.total,
        percent=result.percent,
        grade=result.grade,
        passed=result.passed,
        startedAt=result.attempt.started_at,
        finishedAt=finished_at,
    )


def result_to_list_item(result: Result) -> ResultListItem:
    finished_at = result.attempt.finished_at or result.created_at
    return ResultListItem(
        id=result.id,
        attemptId=result.attempt_id,
        testId=result.test_id,
        ticketId=result.ticket_id or 0,
        testTitle=result.test.title,
        ticketNumber=_ticket_number(result),
        score=result.score,
        total=result.total,
        percent=result.percent,
        grade=result.grade,
        passed=result.passed,
        finishedAt=finished_at,
    )


def get_result(db: Session, user: User, result_id: int) -> ResultDetailResponse:
    return result_to_detail(get_result_for_user(db, user, result_id))


def list_results(db: Session, user: User) -> list[ResultListItem]:
    results = (
        _result_query(db)
        .join(Attempt, Result.attempt_id == Attempt.id)
        .join(Test, Result.test_id == Test.id)
        .outerjoin(Ticket, Result.ticket_id == Ticket.id)
        .filter(Result.user_id == user.id)
        .order_by(Result.created_at.desc())
        .all()
    )
    return [result_to_list_item(result) for result in results]
