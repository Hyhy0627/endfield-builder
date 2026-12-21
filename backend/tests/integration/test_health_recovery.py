import asyncio
from unittest.mock import patch

import httpx
import psycopg

from app.main import app


def test_health_recovers_without_restarting_backend():
    async def check():
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                with patch("psycopg.connect", side_effect=psycopg.OperationalError()):
                    assert (await client.get("/api/v1/health")).status_code == 503

                response = await client.get("/api/v1/health")
                assert response.status_code == 200
                assert response.headers["cache-control"] == "no-store"
                assert response.json() == {"backend": "ok", "database": "ok"}

    asyncio.run(check())
