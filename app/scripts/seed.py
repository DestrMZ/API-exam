from __future__ import annotations

from sqlalchemy.orm import selectinload

from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Question, Test, Ticket, User

TEST_TITLE = "Аттестация по электробезопасности"

QUESTION_TEXTS = [
    "Что необходимо сделать в первую очередь при поражении электрическим током?",
    "Какой документ оформляют перед выполнением работ повышенной опасности?",
    "Кто допускается к самостоятельной работе с электроустановками?",
    "Какой знак предупреждает об опасности поражения электрическим током?",
    "Что нужно сделать перед началом ремонта электрооборудования?",
    "Каким средством проверяют отсутствие напряжения?",
    "Что запрещено делать с поврежденным электроинструментом?",
    "Куда сообщают о выявленной неисправности электрооборудования?",
    "Что относится к средствам индивидуальной защиты электрика?",
    "Когда можно включать оборудование после ремонта?",
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "student").one_or_none()
        if user is None:
            user = User(
                username="student",
                password_hash=hash_password("password123"),
                role="student",
            )
            db.add(user)
            db.flush()

        test = (
            db.query(Test)
            .options(selectinload(Test.tickets).selectinload(Ticket.questions))
            .filter(Test.title == TEST_TITLE)
            .one_or_none()
        )
        if test is None:
            test = Test(
                author_id=user.id,
                title=TEST_TITLE,
                description="Тест для проверки знаний",
            )
            db.add(test)
            db.flush()

        ticket = next((item for item in test.tickets if item.position == 1), None)
        if ticket is None:
            ticket = Ticket(test_id=test.id, position=1)
            db.add(ticket)
            db.flush()

        existing_questions = {question.position: question for question in ticket.questions}
        for position, text in enumerate(QUESTION_TEXTS, start=1):
            question = existing_questions.get(position)
            if question is None:
                question = Question(ticket_id=ticket.id, position=position, correct_index=1)
                db.add(question)
            question.text = text
            question.option_a = "Вызвать скорую помощь"
            question.option_b = "Освободить пострадавшего от действия электрического тока"
            question.option_c = "Начать непрямой массаж сердца"
            question.option_d = "Дать пострадавшему воды"
            question.correct_index = 1

        db.commit()
        print("Seed data created: user=student password=password123")
    finally:
        db.close()


if __name__ == "__main__":
    main()
