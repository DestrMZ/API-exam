import { api } from "../../../shared/api/client";
import type { ResultDetail, ResultListItem } from "../model/types";

export async function getResults() {
  const { data } = await api.get<ResultListItem[]>("/api/results");
  return data;
}

export async function getResult(resultId: number) {
  const { data } = await api.get<ResultDetail>(`/api/results/${resultId}`);
  return data;
}
