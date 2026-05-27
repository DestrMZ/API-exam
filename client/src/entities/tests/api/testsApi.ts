import { api } from "../../../shared/api/client";
import type { TestDetail, TestListItem } from "../model/types";

export async function getTests() {
  const { data } = await api.get<TestListItem[]>("/api/tests");
  return data;
}

export async function getTest(testId: number) {
  const { data } = await api.get<TestDetail>(`/api/tests/${testId}`);
  return data;
}
