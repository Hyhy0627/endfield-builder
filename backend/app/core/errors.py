from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app.schemas.error import ErrorResponse


async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    code = {404: "NOT_FOUND", 422: "VALIDATION_ERROR", 500: "INTERNAL_SERVER_ERROR"}.get(
        exc.status_code, f"HTTP_{exc.status_code}"
    )
    try:
        message = HTTPStatus(exc.status_code).phrase
    except ValueError:
        message = "HTTP error"
    # Exception detail can contain implementation data, even for explicit HTTP 500.
    body = ErrorResponse(code=code, message=message)
    return JSONResponse(status_code=exc.status_code, content=body.model_dump(), headers=exc.headers)


async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    body = ErrorResponse(
        code="VALIDATION_ERROR",
        message="Dữ liệu yêu cầu không hợp lệ.",
        # Omit input, ctx and custom messages: they can echo private request values.
        details=[{"loc": list(error["loc"]), "type": error["type"]} for error in exc.errors()],
    )
    return JSONResponse(status_code=422, content=body.model_dump())


async def database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    body = ErrorResponse(code="DATABASE_ERROR", message="Không thể thực hiện thao tác cơ sở dữ liệu.")
    return JSONResponse(status_code=500, content=body.model_dump())


async def internal_error(request: Request, exc: Exception) -> JSONResponse:
    body = ErrorResponse(code="INTERNAL_SERVER_ERROR", message="Đã xảy ra lỗi nội bộ máy chủ.")
    return JSONResponse(status_code=500, content=body.model_dump())


def register_error_handlers(app: FastAPI) -> None:
    """Register before the application serves requests; run with debug disabled."""
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(SQLAlchemyError, database_error)
    app.add_exception_handler(Exception, internal_error)
