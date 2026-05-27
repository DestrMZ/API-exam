import { api } from "../../../shared/api/client";
import type { LoginRequest, LoginResponse, User } from "../model/types";

export async function login(payload: LoginRequest) {
  const { data } = await api.post<LoginResponse>("/api/auth/login", payload);
  return data;
}

export async function getCurrentUser() {
  const { data } = await api.get<User>("/api/auth/me");
  return data;
}

export async function logout() {
  const { data } = await api.post<{ success: boolean }>("/api/auth/logout");
  return data;
}
