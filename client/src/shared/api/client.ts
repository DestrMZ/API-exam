import axios, { AxiosError } from "axios";

import { config } from "../config/env";
import type { ApiError } from "./types";

export const api = axios.create({
  baseURL: config.apiBaseUrl,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json"
  }
});

export function getApiError(error: unknown): ApiError {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiError>;
    if (axiosError.response?.data?.message) {
      return axiosError.response.data;
    }
  }

  return {
    message: "Не удалось выполнить запрос",
    code: "INTERNAL_ERROR",
    details: null
  };
}
