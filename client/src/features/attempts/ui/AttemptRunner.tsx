import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import { finishAttempt, saveAttemptAnswer } from "../../../entities/attempts/api/attemptsApi";
import type { AttemptDetail } from "../../../entities/attempts/model/types";
import type { AnswerId } from "../../../entities/tickets/model/types";
import { getApiError } from "../../../shared/api/client";
import { Button } from "../../../shared/ui/Button";
import { Notice } from "../../../shared/ui/Notice";

type AttemptRunnerProps = {
  attempt: AttemptDetail;
};

export function AttemptRunner({ attempt }: AttemptRunnerProps) {
  const navigate = useNavigate();
  const [answers, setAnswers] = useState(() => new Map(attempt.answers.map((answer) => [answer.questionId, answer.selectedAnswerId])));
  const [feedback, setFeedback] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [isFinishing, setIsFinishing] = useState(false);

  const answeredCount = useMemo(() => answers.size, [answers]);

  async function handleAnswer(questionId: number, selectedAnswerId: AnswerId) {
    setError(null);
    try {
      const response = await saveAttemptAnswer(attempt.id, { questionId, selectedAnswerId });
      setAnswers((current) => new Map(current).set(questionId, selectedAnswerId));

      if ("isCorrect" in response) {
        setFeedback((current) => ({
          ...current,
          [questionId]: response.isCorrect ? "Верно" : `Неверно. Правильный ответ: ${response.correctAnswerId}`
        }));
      }
    } catch (requestError) {
      setError(getApiError(requestError).message);
    }
  }

  async function handleFinish() {
    setIsFinishing(true);
    setError(null);
    try {
      const result = await finishAttempt(attempt.id);
      navigate(`/results/${result.resultId}`);
    } catch (requestError) {
      setError(getApiError(requestError).message);
    } finally {
      setIsFinishing(false);
    }
  }

  return (
    <section className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">{attempt.mode === "exam" ? "Экзамен" : "Тренировка"}</p>
          <h1>Билет {attempt.ticketId}</h1>
        </div>
        <div className="progress-pill">
          {answeredCount} / {attempt.questions.length}
        </div>
      </div>

      {error ? <Notice tone="error">{error}</Notice> : null}

      <div className="question-list">
        {attempt.questions.map((question) => (
          <article className="question-card" key={question.id}>
            <div className="question-title">
              <span>{question.position}</span>
              <h2>{question.text}</h2>
            </div>
            <div className="answer-grid">
              {question.answers.map((answer) => {
                const isSelected = answers.get(question.id) === answer.id;
                return (
                  <button
                    className={`answer-option ${isSelected ? "selected" : ""}`}
                    key={answer.id}
                    type="button"
                    onClick={() => void handleAnswer(question.id, answer.id)}
                  >
                    <strong>{answer.id}</strong>
                    <span>{answer.text}</span>
                  </button>
                );
              })}
            </div>
            {feedback[question.id] ? <Notice tone="info">{feedback[question.id]}</Notice> : null}
          </article>
        ))}
      </div>

      <div className="sticky-actions">
        <Button type="button" disabled={isFinishing} onClick={() => void handleFinish()}>
          {isFinishing ? "Завершение..." : "Завершить попытку"}
        </Button>
      </div>
    </section>
  );
}
