import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { createAttempt } from "../entities/attempts/api/attemptsApi";
import type { AttemptMode } from "../entities/attempts/model/types";
import { getTickets } from "../entities/tickets/api/ticketsApi";
import type { TicketListItem } from "../entities/tickets/model/types";
import { getApiError } from "../shared/api/client";
import { Button } from "../shared/ui/Button";
import { Loader } from "../shared/ui/Loader";
import { Notice } from "../shared/ui/Notice";

export function TicketsPage() {
  const navigate = useNavigate();
  const { testId } = useParams();
  const numericTestId = Number(testId);
  const [tickets, setTickets] = useState<TicketListItem[]>([]);
  const [mode, setMode] = useState<AttemptMode>("exam");
  const [isLoading, setIsLoading] = useState(true);
  const [pendingTicketId, setPendingTicketId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadTickets() {
      setIsLoading(true);
      setError(null);
      try {
        setTickets(await getTickets(numericTestId));
      } catch (requestError) {
        setError(getApiError(requestError).message);
      } finally {
        setIsLoading(false);
      }
    }

    if (Number.isFinite(numericTestId)) {
      void loadTickets();
    }
  }, [numericTestId]);

  async function handleStart(ticketId: number) {
    setPendingTicketId(ticketId);
    setError(null);
    try {
      const attempt = await createAttempt({ testId: numericTestId, ticketId, mode });
      navigate(`/attempts/${attempt.id}`);
    } catch (requestError) {
      setError(getApiError(requestError).message);
    } finally {
      setPendingTicketId(null);
    }
  }

  if (isLoading) {
    return <Loader />;
  }

  return (
    <section className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Тест #{numericTestId}</p>
          <h1>Билеты</h1>
        </div>
        <Link className="text-link" to="/tests">
          Назад к тестам
        </Link>
      </div>

      <div className="segmented-control" aria-label="Режим прохождения">
        <button className={mode === "exam" ? "active" : ""} type="button" onClick={() => setMode("exam")}>
          Экзамен
        </button>
        <button className={mode === "training" ? "active" : ""} type="button" onClick={() => setMode("training")}>
          Тренировка
        </button>
      </div>

      {error ? <Notice tone="error">{error}</Notice> : null}

      <div className="grid-list compact">
        {tickets.map((ticket) => (
          <article className="item-card" key={ticket.id}>
            <div>
              <h2>Билет {ticket.number}</h2>
              <p>{ticket.questionsCount} вопросов</p>
            </div>
            <Button
              type="button"
              disabled={!ticket.isComplete || pendingTicketId === ticket.id}
              onClick={() => void handleStart(ticket.id)}
            >
              {pendingTicketId === ticket.id ? "Старт..." : "Начать"}
            </Button>
          </article>
        ))}
      </div>
    </section>
  );
}
