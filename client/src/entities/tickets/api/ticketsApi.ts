import { api } from "../../../shared/api/client";
import type { TicketDetail, TicketListItem } from "../model/types";

export async function getTickets(testId: number) {
  const { data } = await api.get<TicketListItem[]>(`/api/tests/${testId}/tickets`);
  return data;
}

export async function getTicket(ticketId: number) {
  const { data } = await api.get<TicketDetail>(`/api/tickets/${ticketId}`);
  return data;
}
