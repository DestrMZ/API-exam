import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getTests } from "../entities/tests/api/testsApi";
import type { TestListItem } from "../entities/tests/model/types";
import { getApiError } from "../shared/api/client";
import { Loader } from "../shared/ui/Loader";
import { Notice } from "../shared/ui/Notice";

export function TestsPage() {
  const [tests, setTests] = useState<TestListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadTests() {
      setIsLoading(true);
      setError(null);
      try {
        setTests(await getTests());
      } catch (requestError) {
        setError(getApiError(requestError).message);
      } finally {
        setIsLoading(false);
      }
    }

    void loadTests();
  }, []);

  if (isLoading) {
    return <Loader />;
  }

  return (
    <section className="content-stack">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Каталог</p>
          <h1>Тесты</h1>
        </div>
      </div>

      {error ? <Notice tone="error">{error}</Notice> : null}

      <div className="grid-list">
        {tests.map((test) => (
          <article className="item-card" key={test.id}>
            <div>
              <h2>{test.title}</h2>
              <p>{test.description ?? "Описание не заполнено"}</p>
            </div>
            <dl className="meta-grid">
              <div>
                <dt>Билетов</dt>
                <dd>{test.ticketsCount}</dd>
              </div>
              <div>
                <dt>Статус</dt>
                <dd>{test.isReady ? "Готов" : "Не готов"}</dd>
              </div>
            </dl>
            <Link className={`button button-primary ${test.isReady ? "" : "disabled-link"}`} to={`/tests/${test.id}/tickets`}>
              Билеты
            </Link>
          </article>
        ))}
      </div>
    </section>
  );
}
