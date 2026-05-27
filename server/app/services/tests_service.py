from __future__ import annotations

from typing import Optional

from fastapi import status
from sqlalchemy.orm import Session, selectinload

from app.core.errors import ApiError
from app.models import Question, Test, Ticket
from app.schemas.tests import TestDetail, TestListItem
from app.schemas.tickets import AnswerOption, QuestionPublic, TicketDetail, TicketListItem

ANSWER_IDS = ("A", "B", "C", "D")
QUESTIONS_PER_TICKET = 10
EXPECTED_QUESTION_POSITIONS = frozenset(range(1, QUESTIONS_PER_TICKET + 1))


def answer_id_for_index(index: int) -> str:
    return ANSWER_IDS[index]


def answer_index_for_id(answer_id: str) -> Optional[int]:
    normalized = answer_id.strip().upper()
    if normalized not in ANSWER_IDS:
        return None
    return ANSWER_IDS.index(normalized)


def question_to_public(question: Question) -> QuestionPublic:
    return QuestionPublic(
        id=question.id,
        position=question.position,
        text=question.text,
        answers=[
            AnswerOption(id="A", text=question.option_a),
            AnswerOption(id="B", text=question.option_b),
            AnswerOption(id="C", text=question.option_c),
            AnswerOption(id="D", text=question.option_d),
        ],
    )


def ticket_to_detail(ticket: Ticket) -> TicketDetail:
    questions = sorted(ticket.questions, key=lambda question: question.position)
    return TicketDetail(
        id=ticket.id,
        testId=ticket.test_id,
        number=ticket.position,
        questions=[question_to_public(question) for question in questions],
    )


def ticket_to_list_item(ticket: Ticket) -> TicketListItem:
    return TicketListItem(
        id=ticket.id,
        testId=ticket.test_id,
        number=ticket.position,
        questionsCount=len(ticket.questions),
        isComplete=ticket_is_complete(ticket),
    )


def ticket_is_complete(ticket: Ticket) -> bool:
    questions = sorted(ticket.questions, key=lambda question: question.position)
    if len(questions) != QUESTIONS_PER_TICKET:
        return False
    if {question.position for question in questions} != EXPECTED_QUESTION_POSITIONS:
        return False
    for question in questions:
        if question.correct_index not in (0, 1, 2, 3):
            return False
        if not question.text.strip():
            return False
        for option in (question.option_a, question.option_b, question.option_c, question.option_d):
            if not option.strip():
                return False
    return True


def test_is_ready_loaded(test: Test) -> bool:
    return bool(test.tickets) and all(ticket_is_complete(ticket) for ticket in test.tickets)


def get_test_or_404(db: Session, test_id: int) -> Test:
    test = (
        db.query(Test)
        .options(selectinload(Test.tickets).selectinload(Ticket.questions))
        .filter(Test.id == test_id)
        .one_or_none()
    )
    if test is None:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Тест не найден", "NOT_FOUND")
    return test


def get_ticket_or_404(db: Session, ticket_id: int) -> Ticket:
    ticket = (
        db.query(Ticket)
        .options(selectinload(Ticket.questions), selectinload(Ticket.test))
        .filter(Ticket.id == ticket_id)
        .one_or_none()
    )
    if ticket is None:
        raise ApiError(status.HTTP_404_NOT_FOUND, "Билет не найден", "NOT_FOUND")
    return ticket


def list_tests(db: Session) -> list[TestListItem]:
    tests = (
        db.query(Test)
        .options(selectinload(Test.tickets).selectinload(Ticket.questions))
        .order_by(Test.created_at.desc())
        .all()
    )
    return [
        TestListItem(
            id=test.id,
            title=test.title,
            description=test.description,
            ticketsCount=len(test.tickets),
            isReady=test_is_ready_loaded(test),
        )
        for test in tests
    ]


def get_test_detail(db: Session, test_id: int) -> TestDetail:
    test = get_test_or_404(db, test_id)
    return TestDetail(
        id=test.id,
        title=test.title,
        description=test.description,
        ticketsCount=len(test.tickets),
        questionsPerTicket=QUESTIONS_PER_TICKET,
        isReady=test_is_ready_loaded(test),
    )


def list_tickets(db: Session, test_id: int) -> list[TicketListItem]:
    test = get_test_or_404(db, test_id)
    return [ticket_to_list_item(ticket) for ticket in sorted(test.tickets, key=lambda item: item.position)]


def get_ticket_detail(db: Session, ticket_id: int) -> TicketDetail:
    return ticket_to_detail(get_ticket_or_404(db, ticket_id))
