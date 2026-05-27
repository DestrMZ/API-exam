export type TestListItem = {
  id: number;
  title: string;
  description: string | null;
  ticketsCount: number;
  isReady: boolean;
};

export type TestDetail = TestListItem & {
  questionsPerTicket: number;
};
