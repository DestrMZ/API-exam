from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    message: str
    code: str
    details: Any = None


class SuccessResponse(BaseModel):
    success: bool
