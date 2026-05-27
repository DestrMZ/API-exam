from __future__ import annotations

from typing import Any, Union

from fastapi import HTTPException, Request, status
from fastapi.exception_handlers import (
    http_exception_handler as fastapi_http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErrorResponse(BaseModel):
    message: str
    code: str
    details: Any = None


class ApiError(Exception):
    def __init__(
        self,
        status_code: int,
        message: str,
        code: str,
        details: Any = None,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.code = code
        self.details = details


def api_error_response(error: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status_code,
        content=ErrorResponse(
            message=error.message,
            code=error.code,
            details=error.details,
        ).model_dump(),
    )


async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return api_error_response(exc)


def _is_api_request(request: Request) -> bool:
    return request.url.path.startswith("/api")


def _http_error_code(status_code: int) -> str:
    if status_code == status.HTTP_401_UNAUTHORIZED:
        return "AUTH_REQUIRED"
    if status_code == status.HTTP_403_FORBIDDEN:
        return "FORBIDDEN"
    if status_code == status.HTTP_404_NOT_FOUND:
        return "NOT_FOUND"
    return "INTERNAL_ERROR" if status_code >= 500 else "VALIDATION_ERROR"


async def http_exception_handler(request: Request, exc: Union[HTTPException, StarletteHTTPException]):
    if not _is_api_request(request):
        return await fastapi_http_exception_handler(request, exc)
    message = exc.detail if isinstance(exc.detail, str) else "Ошибка HTTP-запроса"
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            message=message,
            code=_http_error_code(exc.status_code),
            details=None if isinstance(exc.detail, str) else exc.detail,
        ).model_dump(),
        headers=exc.headers,
    )


async def validation_error_handler(request: Request, exc: RequestValidationError):
    if not _is_api_request(request):
        return await request_validation_exception_handler(request, exc)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            message="Ошибка валидации запроса",
            code="VALIDATION_ERROR",
            details=exc.errors(),
        ).model_dump(),
    )


async def internal_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            message="Внутренняя ошибка сервера",
            code="INTERNAL_ERROR",
            details=None,
        ).model_dump(),
    )


ERROR_RESPONSES = {
    400: {"model": ErrorResponse},
    401: {"model": ErrorResponse},
    403: {"model": ErrorResponse},
    404: {"model": ErrorResponse},
    409: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
}
