# Electricity Safety Tests Backend

API-only FastAPI backend for the electricity safety exam app.

The React frontend must use only HTTP JSON endpoints under `/api`. It must not read PostgreSQL directly, render Jinja templates, submit HTML forms, or calculate exam results on the client.

## Stack

- FastAPI
- SQLAlchemy
- PostgreSQL with `psycopg`
- Alembic migrations
- session cookie auth for API requests
- Pydantic request/response schemas

## Project Structure

```text
app/
  main.py              FastAPI app, CORS, session middleware, /api router
  config.py            Environment settings
  database.py          SQLAlchemy engine, session, Base
  models.py            SQLAlchemy models

  api/                 JSON routes with /api prefix
  schemas/             Pydantic request/response schemas
  services/            Business logic and grading
  core/                Security and API error handling
  scripts/seed.py      Demo user, test, ticket, and questions

alembic/               Database migrations
docker-compose.yml     Local PostgreSQL
FRONTEND_API.md        Frontend integration contract
```

## Local Run

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create local environment file:

```bash
cp .env.example .env
```

Start PostgreSQL:

```bash
docker compose up -d postgres
```

Apply migrations:

```bash
alembic upgrade head
```

Seed demo data:

```bash
python -m app.scripts.seed
```

Run backend:

```bash
uvicorn app.main:app --reload
```

Swagger:

```text
http://localhost:8000/docs
```

## Demo User

```text
login: student
password: password123
```

## Frontend Integration

Use [FRONTEND_API.md](/Users/ivmaslennikov/Documents/GitHub/Electicity-safety-testsDima/FRONTEND_API.md) as the frontend handoff document.

Short flow:

```text
POST /api/auth/login
GET /api/auth/me
GET /api/tests
GET /api/tests/{testId}/tickets
GET /api/tickets/{ticketId}
POST /api/attempts
POST /api/attempts/{attemptId}/answers
POST /api/attempts/{attemptId}/finish
GET /api/results/{resultId}
```

For browser requests, enable cookies:

```ts
fetch(url, { credentials: "include" })
```

or:

```ts
axios.defaults.withCredentials = true;
```

## API Error Format

```json
{
  "message": "Описание ошибки",
  "code": "ERROR_CODE",
  "details": null
}
```

Common codes:

```text
AUTH_REQUIRED
INVALID_CREDENTIALS
FORBIDDEN
NOT_FOUND
VALIDATION_ERROR
ATTEMPT_ALREADY_FINISHED
ANSWER_NOT_ALLOWED
TEST_NOT_READY
INTERNAL_ERROR
```
