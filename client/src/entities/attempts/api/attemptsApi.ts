import { api } from "../../../shared/api/client";
import type {
  Attempt,
  AttemptAnswerRequest,
  AttemptCreateRequest,
  AttemptDetail,
  AttemptFinishResponse,
  SaveAnswerResponse
} from "../model/types";

export async function createAttempt(payload: AttemptCreateRequest) {
  const { data } = await api.post<Attempt>("/api/attempts", payload);
  return data;
}

export async function getAttempt(attemptId: number) {
  const { data } = await api.get<AttemptDetail>(`/api/attempts/${attemptId}`);
  return data;
}

export async function saveAttemptAnswer(attemptId: number, payload: AttemptAnswerRequest) {
  const { data } = await api.post<SaveAnswerResponse>(`/api/attempts/${attemptId}/answers`, payload);
  return data;
}

export async function finishAttempt(attemptId: number) {
  const { data } = await api.post<AttemptFinishResponse>(`/api/attempts/${attemptId}/finish`);
  return data;
}
