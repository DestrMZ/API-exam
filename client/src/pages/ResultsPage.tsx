import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getResults } from "../entities/results/api/resultsApi";
import type { ResultListItem } from "../entities/results/model/types";
import { getApiError } from "../shared/api/client";
import { formatDate } from "../shared/lib/formatDate";
import { Loader } from "../shared/ui/Loader";
import { Notice } from "../shared/ui/Notice";

export function ResultsPage() {
  const [results, setResults] = useState<ResultListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadResults() {
      setIsLoading(true);
      setError(null);
      try {
        setResults(await getResults());
      } catch (requestError) {
        setError(getApiError(requestError).message);
      } finally {
        setIsLoading(false);
      }
    }

    void loadResults();
  }, []);

  if (isLoading) {
    return <Loader />;
  }

  return (
    <section className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">История</p>
          <h1>Результаты</h1>
        </div>
      </div>

      {error ? <Notice tone="error">{error}</Notice> : null}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Тест</th>
              <th>Билет</th>
              <th>Балл</th>
              <th>Оценка</th>
              <th>Дата</th>
            </tr>
          </thead>
          <tbody>
            {results.map((result) => (
              <tr key={result.id}>
                <td>
                  <Link to={`/results/${result.id}`}>{result.testTitle}</Link>
                </td>
                <td>{result.ticketNumber}</td>
                <td>
                  {result.score} / {result.total} ({result.percent}%)
                </td>
                <td>{result.grade}</td>
                <td>{formatDate(result.finishedAt)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
