import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { getAttempt } from "../entities/attempts/api/attemptsApi";
import type { AttemptDetail } from "../entities/attempts/model/types";
import { AttemptRunner } from "../features/attempts/ui/AttemptRunner";
import { getApiError } from "../shared/api/client";
import { Loader } from "../shared/ui/Loader";
import { Notice } from "../shared/ui/Notice";

export function AttemptPage() {
  const { attemptId } = useParams();
  const numericAttemptId = Number(attemptId);
  const [attempt, setAttempt] = useState<AttemptDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadAttempt() {
      setIsLoading(true);
      setError(null);
      try {
        setAttempt(await getAttempt(numericAttemptId));
      } catch (requestError) {
        setError(getApiError(requestError).message);
      } finally {
        setIsLoading(false);
      }
    }

    if (Number.isFinite(numericAttemptId)) {
      void loadAttempt();
    }
  }, [numericAttemptId]);

  if (isLoading) {
    return <Loader />;
  }

  if (error) {
    return <Notice tone="error">{error}</Notice>;
  }

  if (!attempt) {
    return <Notice tone="error">Попытка не найдена</Notice>;
  }

  return <AttemptRunner attempt={attempt} />;
}
