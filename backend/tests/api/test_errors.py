import asyncio

import httpx
import pytest
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_session
from app.core.errors import register_error_handlers
from app.main import app


def request(target, method, path, **kwargs):
    async def send():
        transport = httpx.ASGITransport(app=target, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def assert_error(response, status, code):
    assert response.status_code == status
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    assert set(body) == {"code", "message", "details"}
    assert body["code"] == code
    assert isinstance(body["message"], str) and body["message"]
    assert "private-marker" not in response.text
    assert "Traceback" not in response.text
    return body


def test_missing_route_uses_error_envelope():
    assert_error(request(app, "GET", "/not-a-route"), 404, "NOT_FOUND")


@pytest.mark.parametrize("error, code", [
    (RuntimeError("private-marker"), "INTERNAL_SERVER_ERROR"),
    (SQLAlchemyError("private-marker"), "DATABASE_ERROR"),
])
def test_unhandled_dependency_errors_are_safe(error, code):
    def fail_session():
        raise error

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_session] = fail_session
    try:
        body = assert_error(request(app, "GET", "/api/v1/health"), 500, code)
        assert body["details"] is None
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


class Input(BaseModel):
    count: int


@pytest.fixture
def probe():
    target = FastAPI()
    register_error_handlers(target)

    @target.post("/validate/{number}")
    def validate(number: int, body: Input, limit: int):
        return body

    @target.get("/http/{status}")
    def http_error(status: int):
        raise HTTPException(status, detail="private-marker", headers={"Retry-After": "5"})

    return target


@pytest.mark.parametrize("path, kwargs, location", [
    ("/validate/1?limit=1", {"json": {"count": "private-marker"}}, "body"),
    ("/validate/private-marker?limit=1", {"json": {"count": 1}}, "path"),
    ("/validate/1?limit=private-marker", {"json": {"count": 1}}, "query"),
    ("/validate/1?limit=1", {"content": '{"private-marker":'}, "body"),
])
def test_validation_errors_are_sanitized(probe, path, kwargs, location):
    body = assert_error(request(probe, "POST", path, **kwargs), 422, "VALIDATION_ERROR")
    assert body["details"][0]["loc"][0] == location
    assert set(body["details"][0]) == {"loc", "type"}


@pytest.mark.parametrize("status, code", [(404, "NOT_FOUND"), (500, "INTERNAL_SERVER_ERROR"), (429, "HTTP_429")])
def test_http_errors_preserve_status_and_headers(probe, status, code):
    response = request(probe, "GET", f"/http/{status}")
    assert_error(response, status, code)
    assert response.headers["retry-after"] == "5"


def test_method_not_allowed_preserves_allow_header():
    response = request(app, "POST", "/api/v1/health")
    assert_error(response, 405, "HTTP_405")
    assert "GET" in response.headers["allow"]


def test_openapi_documents_common_errors_and_keeps_health_503():
    responses = app.openapi()["paths"]["/api/v1/health"]["get"]["responses"]
    for status in ("404", "422", "500"):
        assert responses[status]["content"]["application/json"]["schema"]["$ref"] == "#/components/schemas/ErrorResponse"
    assert responses["503"]["content"]["application/json"]["schema"]["$ref"] == "#/components/schemas/DatabaseUnavailable"
