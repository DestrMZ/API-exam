from __future__ import annotations

from fastapi import APIRouter

from app.api import attempts, auth, results, tests, tickets

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(tests.router)
api_router.include_router(tickets.router)
api_router.include_router(attempts.router)
api_router.include_router(results.router)
