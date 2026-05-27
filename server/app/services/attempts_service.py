from __future__ import annotations

import datetime as dt
from typing import Optional, Union

from fastapi import status
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.models import Attempt, Question, Result, Test, Ticket, User, UserAnswer
from app.schemas.attempts import (
    AttemptAnswerPublic,
    AttemptAnswerRequest,
    AttemptCreateRequest,
    AttemptCreateResponse,
    AttemptDetailResponse,
    ExamAnswerResponse,
    TrainingAnswerResponse,
)
from app.schemas.results import AttemptFinishResponse
from app.services.grading_service import calculate_grade
from app.services.tests_service import (
    answer_id_for_index,
    answer_index_for_id,
    question_to_public,
    test_is_ready_loaded,
    ticket_is_complete,
)


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _load_test_with_ticket(db: Session, test_id: int, ticket_id: int) -> tuple[Test, Ticket]:
    test = (
        db.query(Test)
        .options(selectinload(Test.tickets).selectinload(Ticket.questions))
        .filter(Test.id == test_id)
        .one_or_none()
    )
    if test is None:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Тест не найден", "NOT_FOUND")
    ticket = next((item for item in test.tickets if item.id == ticket_id), None)
    if ticket is None:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Билет не найден", "NOT_FOUND")
    return test, ticket


def _load_attempt(db: Session, attempt_id: int) -> Optional[Attempt]:
    return (
        db.query(Attempt)
        .options(
            selectinload(Attempt.ticket).selectinload(Ticket.questions),
            selectinload(Attempt.test),
            selectinload(Attempt.user_answers).selectinload(UserAnswer.question),
            selectinload(Attempt.result),
        )
        .filter(Attempt.id == attempt_id)
        .one_or_none()
    )


def get_attempt_for_user(db: Session, user: User, attempt_id: int) -> Attempt:
    attempt = _load_attempt(db, attempt_id)
    if attempt is None or attempt.user_id != user.id or attempt.ticket_id is None:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Попытка не найдена", "NOT_FOUND")
    return attempt


def _attempt_questions(attempt: Attempt) -> list[Question]:
    if attempt.ticket is None:
        return []
    return sorted(attempt.ticket.questions, key=lambda question: question.position)


def _attempt_answers(attempt: Attempt) -> list[AttemptAnswerPublic]:
    answers: list[AttemptAnswerPublic] = []
    for answer in sorted(attempt.user_answers, key=lambda item: item.question.position):
        if answer.selected_index is None:
            continue
        answers.append(
            AttemptAnswerPublic(
                questionId=answer.question_id,
                selectedAnswerId=answer_id_for_index(answer.selected_index),
            )
        )
    return answers


def attempt_to_create_response(attempt: Attempt) -> AttemptCreateResponse:
    questions = _attempt_questions(attempt)
    return AttemptCreateResponse(
        id=attempt.id,
        testId=attempt.test_id,
        ticketId=attempt.ticket_id or 0,
        mode=attempt.mode,
        status=attempt.status,
        startedAt=attempt.started_at,
        finishedAt=attempt.finished_at,
        questions=[question_to_public(question) for question in questions],
    )


def attempt_to_detail_response(attempt: Attempt) -> AttemptDetailResponse:
    base = attempt_to_create_response(attempt)
    return AttemptDetailResponse(
        **base.model_dump(),
        answers=_attempt_answers(attempt),
    )


def create_attempt(db: Session, user: User, payload: AttemptCreateRequest) -> AttemptCreateResponse:
    test, ticket = _load_test_with_ticket(db, payload.testId, payload.ticketId)
    if not test_is_ready_loaded(test) or not ticket_is_complete(ticket):
        raise ApiError(status.HTTP_409_CONFLICT, "Тест не готов к прохождению", "TEST_NOT_READY")

    attempt = Attempt(
        user_id=user.id,
        test_id=test.id,
        ticket_id=ticket.id,
        mode=payload.mode,
        status="in_progress",
        started_at=_now(),
    )
    db.add(attempt)
    db.commit()
    attempt = get_attempt_for_user(db, user, attempt.id)
    return attempt_to_create_response(attempt)


def get_attempt(db: Session, user: User, attempt_id: int) -> AttemptDetailResponse:
    return attempt_to_detail_response(get_attempt_for_user(db, user, attempt_id))


def save_answer(
    db: Session,
    user: User,
    attempt_id: int,
    payload: AttemptAnswerRequest,
) -> Union[ExamAnswerResponse, TrainingAnswerResponse]:
    attempt = get_attempt_for_user(db, user, attempt_id)
    if attempt.status == "finished":
        raise ApiError(
            status.HTTP_409_CONFLICT,
            "Попытка уже завершена",
            "ATTEMPT_ALREADY_FINISHED",
        )

    selected_index = answer_index_for_id(payload.selectedAnswerId)
    if selected_index is None:
        raise ApiError(status.HTTP_400_BAD_REQUEST, "Недопустимый вариант ответа", "ANSWER_NOT_ALLOWED")

    questions_by_id = {question.id: question for question in _attempt_questions(attempt)}
    question = questions_by_id.get(payload.questionId)
    if question is None:
        raise ApiError(
            status.HTTP_400_BAD_REQUEST,
            "Вопрос не относится к текущей попытке",
            "ANSWER_NOT_ALLOWED",
        )

    answer = (
        db.query(UserAnswer)
        .filter(UserAnswer.attempt_id == attempt.id, UserAnswer.question_id == question.id)
        .one_or_none()
    )
    if answer is None:
        answer = UserAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_index=selected_index,
            created_at=_now(),
            updated_at=_now(),
        )
        db.add(answer)
    else:
        answer.selected_index = selected_index
        answer.updated_at = _now()
    db.commit()

    if attempt.mode == "training":
        return TrainingAnswerResponse(
            saved=True,
            isCorrect=selected_index == question.correct_index,
            correctAnswerId=answer_id_for_index(question.correct_index),
            explanation=None,
        )
    return ExamAnswerResponse(saved=True)


def finish_attempt(db: Session, user: User, attempt_id: int) -> AttemptFinishResponse:
    attempt = get_attempt_for_user(db, user, attempt_id)
    if attempt.status == "finished" and attempt.result is not None:
        return result_to_finish_response(attempt.result)

    questions = _attempt_questions(attempt)
    answers_by_question = {
        answer.question_id: answer.selected_index
        for answer in attempt.user_answers
        if answer.selected_index is not None
    }
    score = sum(1 for question in questions if answers_by_question.get(question.id) == question.correct_index)
    total = len(questions)
    percent, grade, passed = calculate_grade(score, total)

    finished_at = _now()
    attempt.status = "finished"
    attempt.finished_at = finished_at

    result = attempt.result
    if result is None:
        result = Result(
            user_id=user.id,
            attempt_id=attempt.id,
            test_id=attempt.test_id,
            ticket_id=attempt.ticket_id,
            score=score,
            total=total,
            percent=percent,
            grade=grade,
            passed=passed,
        )
        db.add(result)
    else:
        result.score = score
        result.total = total
        result.percent = percent
        result.grade = grade
        result.passed = passed
    db.commit()
    db.refresh(result)
    return result_to_finish_response(result)


def result_to_finish_response(result: Result) -> AttemptFinishResponse:
    return AttemptFinishResponse(
        resultId=result.id,
        attemptId=result.attempt_id,
        testId=result.test_id,
        ticketId=result.ticket_id or 0,
        score=result.score,
        total=result.total,
        percent=result.percent,
        grade=result.grade,
        passed=result.passed,
        finishedAt=result.attempt.finished_at or result.created_at,
    )
