import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getResult } from "../entities/results/api/resultsApi";
import type { ResultDetail } from "../entities/results/model/types";
import { getApiError } from "../shared/api/client";
import { formatDate } from "../shared/lib/formatDate";
import { Loader } from "../shared/ui/Loader";
import { Notice } from "../shared/ui/Notice";

export function ResultDetailPage() {
  const { resultId } = useParams();
  const numericResultId = Number(resultId);
  const [result, setResult] = useState<ResultDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadResult() {
      setIsLoading(true);
      setError(null);
      try {
        setResult(await getResult(numericResultId));
      } catch (requestError) {
        setError(getApiError(requestError).message);
      } finally {
        setIsLoading(false);
      }
    }

    if (Number.isFinite(numericResultId)) {
      void loadResult();
    }
  }, [numericResultId]);

  if (isLoading) {
    return <Loader />;
  }

  if (error) {
    return <Notice tone="error">{error}</Notice>;
  }

  if (!result) {
    return <Notice tone="error">Результат не найден</Notice>;
  }

  return (
    <section className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Результат #{result.id}</p>
          <h1>{result.testTitle}</h1>
        </div>
        <Link className="text-link" to="/results">
          Все результаты
        </Link>
      </div>

      <div className="result-summary">
        <div>
          <span>Балл</span>
          <strong>
            {result.score} / {result.total}
          </strong>
        </div>
        <div>
          <span>Процент</span>
          <strong>{result.percent}%</strong>
        </div>
        <div>
          <span>Оценка</span>
          <strong>{result.grade}</strong>
        </div>
        <div>
          <span>Итог</span>
          <strong>{result.passed ? "Сдано" : "Не сдано"}</strong>
        </div>
      </div>

      <dl className="details-list">
        <div>
          <dt>Билет</dt>
          <dd>{result.ticketNumber}</dd>
        </div>
        <div>
          <dt>Начало</dt>
          <dd>{formatDate(result.startedAt)}</dd>
        </div>
        <div>
          <dt>Завершение</dt>
          <dd>{formatDate(result.finishedAt)}</dd>
        </div>
      </dl>
    </section>
  );
}
