import asyncio

import httpx

from app.main import app


def test_api_documentation():
    async def fetch_docs():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/docs"), await client.get("/openapi.json")

    docs, schema = asyncio.run(fetch_docs())
    assert docs.status_code == 200
    assert "text/html" in docs.headers["content-type"]
    assert schema.status_code == 200
    assert schema.json()["info"]["title"] == "Arknights: Endfield AI Team Builder"
