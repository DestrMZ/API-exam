import type { AnswerId, Question } from "../../tickets/model/types";

export type AttemptMode = "training" | "exam";
export type AttemptStatus = "in_progress" | "finished" | "cancelled" | "expired";

export type AttemptCreateRequest = {
  testId: number;
  ticketId: number;
  mode: AttemptMode;
};

export type AttemptAnswerRequest = {
  questionId: number;
  selectedAnswerId: AnswerId;
};

export type AttemptAnswer = AttemptAnswerRequest;

export type Attempt = {
  id: number;
  testId: number;
  ticketId: number;
  mode: AttemptMode;
  status: AttemptStatus;
  startedAt: string;
  finishedAt: string | null;
  questions: Question[];
};

export type AttemptDetail = Attempt & {
  answers: AttemptAnswer[];
};

export type ExamAnswerResponse = {
  saved: true;
};

export type TrainingAnswerResponse = ExamAnswerResponse & {
  isCorrect: boolean;
  correctAnswerId: AnswerId;
  explanation: string | null;
};

export type SaveAnswerResponse = ExamAnswerResponse | TrainingAnswerResponse;

export type AttemptFinishResponse = {
  resultId: number;
  attemptId: number;
  testId: number;
  ticketId: number;
  score: number;
  total: number;
  percent: number;
  grade: string;
  passed: boolean;
  finishedAt: string;
};
