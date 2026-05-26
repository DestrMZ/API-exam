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
