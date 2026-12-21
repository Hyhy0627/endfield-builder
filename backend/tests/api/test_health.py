import asyncio
from unittest.mock import patch

import httpx
import psycopg

from app.main import app


def test_health_contract():
    responses = app.openapi()["paths"]["/api/v1/health"]["get"]["responses"]
    for status, model in (("200", "HealthStatus"), ("503", "DatabaseUnavailable")):
        schema = responses[status]["content"]["application/json"]["schema"]
        assert schema["$ref"] == f"#/components/schemas/{model}"


def test_startup_without_postgres_returns_safe_503():
    async def check():
        error = psycopg.OperationalError("private connection details")
        with patch("psycopg.connect", side_effect=error) as connect:
            async with app.router.lifespan_context(app):
                connect.assert_not_called()
                transport = httpx.ASGITransport(app=app)
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    response = await client.get("/api/v1/health")
                    assert response.status_code == 503
                    assert response.headers["cache-control"] == "no-store"
                    assert response.json() == {
                        "code": "DATABASE_UNAVAILABLE",
                        "message": "Không thể kết nối PostgreSQL.",
                        "details": {"backend": "ok", "database": "unavailable"},
                    }
                    assert (await client.get("/openapi.json")).status_code == 200

    asyncio.run(check())
