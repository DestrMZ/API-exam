# Frontend API Contract

This document is for the React + TypeScript frontend developer.

Frontend must communicate with the backend through HTTP JSON API only. Do not connect to PostgreSQL from the frontend. The backend owns database access, authorization, attempt state, grading, and result calculation.

## Base URL

Local backend:

```text
http://localhost:8000
```

All API routes have the `/api` prefix.

## Auth And Cookies

Auth is session-cookie based.

After successful login, backend sets a session cookie. The frontend must send credentials with every API request.

Fetch:

```ts
const apiBaseUrl = "http://localhost:8000";

async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers ?? {}),
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw data;
  }

  return data as T;
}
```

Axios:

```ts
import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true,
});
```

Allowed frontend origin in local dev:

```text
http://localhost:5173
```

## Error Shape

Every API error uses this JSON shape:

```ts
type ApiError = {
  message: string;
  code:
    | "AUTH_REQUIRED"
    | "INVALID_CREDENTIALS"
    | "FORBIDDEN"
    | "NOT_FOUND"
    | "VALIDATION_ERROR"
    | "ATTEMPT_ALREADY_FINISHED"
    | "ANSWER_NOT_ALLOWED"
    | "TEST_NOT_READY"
    | "INTERNAL_ERROR";
  details: unknown | null;
};
```

Example:

```json
{
  "message": "Пользователь не авторизован",
  "code": "AUTH_REQUIRED",
  "details": null
}
```

Protected endpoints return `401 AUTH_REQUIRED` when the session is missing or expired.

## Auth Endpoints

### Login

```http
POST /api/auth/login
```

Request:

```json
{
  "login": "student",
  "password": "password123"
}
```

Response `200`:

```json
{
  "user": {
    "id": 1,
    "username": "student",
    "fullName": null,
    "role": "student"
  }
}
```

Invalid credentials response `401`:

```json
{
  "message": "Неверный логин или пароль",
  "code": "INVALID_CREDENTIALS",
  "details": null
}
```

### Current User

```http
GET /api/auth/me
```

Response `200`:

```json
{
  "id": 1,
  "username": "student",
  "fullName": null,
  "role": "student"
}
```

### Logout

```http
POST /api/auth/logout
```

Response `200`:

```json
{
  "success": true
}
```

## Tests And Tickets

### List Tests

```http
GET /api/tests
```

Response:

```json
[
  {
    "id": 1,
    "title": "Аттестация по электробезопасности",
    "description": "Тест для проверки знаний",
    "ticketsCount": 1,
    "isReady": true
  }
]
```

### Test Detail

```http
GET /api/tests/{testId}
```

Response:

```json
{
  "id": 1,
  "title": "Аттестация по электробезопасности",
  "description": "Тест для проверки знаний",
  "ticketsCount": 1,
  "questionsPerTicket": 10,
  "isReady": true
}
```

### List Tickets For Test

```http
GET /api/tests/{testId}/tickets
```

Response:

```json
[
  {
    "id": 1,
    "testId": 1,
    "number": 1,
    "questionsCount": 10,
    "isComplete": true
  }
]
```

### Ticket Detail

```http
GET /api/tickets/{ticketId}
```

Response:

```json
{
  "id": 1,
  "testId": 1,
  "number": 1,
  "questions": [
    {
      "id": 101,
      "position": 1,
      "text": "Что необходимо сделать в первую очередь при поражении электрическим током?",
      "answers": [
        { "id": "A", "text": "Вызвать скорую помощь" },
        { "id": "B", "text": "Освободить пострадавшего от действия электрического тока" },
        { "id": "C", "text": "Начать непрямой массаж сердца" },
        { "id": "D", "text": "Дать пострадавшему воды" }
      ]
    }
  ]
}
```

Ticket endpoints do not expose `correct_index`, `correctAnswerId`, or `isCorrect`.

## Attempt Flow

The frontend displays questions and sends answers. The backend stores answers, finishes attempts, and calculates the result.

### Create Attempt

```http
POST /api/attempts
```

Request:

```json
{
  "testId": 1,
  "ticketId": 1,
  "mode": "exam"
}
```

`mode` can be:

```text
training
exam
```

Response `201`:

```json
{
  "id": 123,
  "testId": 1,
  "ticketId": 1,
  "mode": "exam",
  "status": "in_progress",
  "startedAt": "2026-05-17T19:00:00Z",
  "finishedAt": null,
  "questions": [
    {
      "id": 101,
      "position": 1,
      "text": "Текст вопроса",
      "answers": [
        { "id": "A", "text": "Вариант A" },
        { "id": "B", "text": "Вариант B" },
        { "id": "C", "text": "Вариант C" },
        { "id": "D", "text": "Вариант D" }
      ]
    }
  ]
}
```

### Restore Attempt

Use this after page refresh.

```http
GET /api/attempts/{attemptId}
```

Response:

```json
{
  "id": 123,
  "testId": 1,
  "ticketId": 1,
  "mode": "exam",
  "status": "in_progress",
  "startedAt": "2026-05-17T19:00:00Z",
  "finishedAt": null,
  "answers": [
    {
      "questionId": 101,
      "selectedAnswerId": "B"
    }
  ],
  "questions": []
}
```

The real response includes the same public `questions` structure as attempt creation.

### Save Answer

```http
POST /api/attempts/{attemptId}/answers
```

Request:

```json
{
  "questionId": 101,
  "selectedAnswerId": "B"
}
```

Exam response:

```json
{
  "saved": true
}
```

Training response:

```json
{
  "saved": true,
  "isCorrect": true,
  "correctAnswerId": "B",
  "explanation": null
}
```

Rules:

- Answers can be overwritten while attempt status is `in_progress`.
- Finished attempts reject new answers with `409 ATTEMPT_ALREADY_FINISHED`.
- Exam mode never returns correctness data before finish.

### Finish Attempt

```http
POST /api/attempts/{attemptId}/finish
```

The frontend does not send score. The backend calculates everything.

Response:

```json
{
  "resultId": 555,
  "attemptId": 123,
  "testId": 1,
  "ticketId": 1,
  "score": 8,
  "total": 10,
  "percent": 80,
  "grade": "удовлетворительно",
  "passed": true,
  "finishedAt": "2026-05-17T19:15:00Z"
}
```

## Results

### Result Detail

```http
GET /api/results/{resultId}
```

Response:

```json
{
  "id": 555,
  "attemptId": 123,
  "testId": 1,
  "ticketId": 1,
  "testTitle": "Аттестация по электробезопасности",
  "ticketNumber": 1,
  "score": 8,
  "total": 10,
  "percent": 80,
  "grade": "удовлетворительно",
  "passed": true,
  "startedAt": "2026-05-17T19:00:00Z",
  "finishedAt": "2026-05-17T19:15:00Z"
}
```

### Results List

```http
GET /api/results
```

Response:

```json
[
  {
    "id": 555,
    "attemptId": 123,
    "testId": 1,
    "ticketId": 1,
    "testTitle": "Аттестация по электробезопасности",
    "ticketNumber": 1,
    "score": 8,
    "total": 10,
    "percent": 80,
    "grade": "удовлетворительно",
    "passed": true,
    "finishedAt": "2026-05-17T19:15:00Z"
  }
]
```

## Recommended Frontend Flow

1. On app start, call `GET /api/auth/me`.
2. If `401 AUTH_REQUIRED`, show login screen.
3. After login, load `GET /api/tests`.
4. User selects test, then load `GET /api/tests/{testId}/tickets`.
5. User selects ticket, then create attempt with `POST /api/attempts`.
6. Save each selected answer with `POST /api/attempts/{attemptId}/answers`.
7. On submit, call `POST /api/attempts/{attemptId}/finish`.
8. Show backend result. Do not recalculate result in frontend.

## TypeScript Types

```ts
type AnswerId = "A" | "B" | "C" | "D";
type AttemptMode = "training" | "exam";
type AttemptStatus = "in_progress" | "finished" | "cancelled" | "expired";

type User = {
  id: number;
  username: string;
  fullName: string | null;
  role: string;
};

type AnswerOption = {
  id: AnswerId;
  text: string;
};

type Question = {
  id: number;
  position: number;
  text: string;
  answers: AnswerOption[];
};

type Attempt = {
  id: number;
  testId: number;
  ticketId: number;
  mode: AttemptMode;
  status: AttemptStatus;
  startedAt: string;
  finishedAt: string | null;
  questions: Question[];
};

type SavedAnswer = {
  questionId: number;
  selectedAnswerId: AnswerId;
};

type Result = {
  resultId?: number;
  id?: number;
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
```
