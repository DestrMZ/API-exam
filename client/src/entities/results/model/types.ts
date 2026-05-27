export type ResultListItem = {
  id: number;
  attemptId: number;
  testId: number;
  ticketId: number;
  testTitle: string;
  ticketNumber: number;
  score: number;
  total: number;
  percent: number;
  grade: string;
  passed: boolean;
  finishedAt: string;
};

export type ResultDetail = ResultListItem & {
  startedAt: string;
};
