export type ApiErrorCode =
  | "AUTH_REQUIRED"
  | "INVALID_CREDENTIALS"
  | "FORBIDDEN"
  | "NOT_FOUND"
  | "VALIDATION_ERROR"
  | "ATTEMPT_ALREADY_FINISHED"
  | "ANSWER_NOT_ALLOWED"
  | "TEST_NOT_READY"
  | "INTERNAL_ERROR";

export type ApiError = {
  message: string;
  code: ApiErrorCode;
  details: unknown | null;
};
