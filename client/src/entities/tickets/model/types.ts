export type AnswerId = "A" | "B" | "C" | "D";

export type AnswerOption = {
  id: AnswerId;
  text: string;
};

export type Question = {
  id: number;
  position: number;
  text: string;
  answers: AnswerOption[];
};

export type TicketListItem = {
  id: number;
  testId: number;
  number: number;
  questionsCount: number;
  isComplete: boolean;
};

export type TicketDetail = {
  id: number;
  testId: number;
  number: number;
  questions: Question[];
};
