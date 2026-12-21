import asyncio
import os

import httpx
from fastapi import Depends, FastAPI
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.main import app


def test_postgres_session_lifecycle():
    async def check_database():
        probe = FastAPI(lifespan=app.router.lifespan_context)

        @probe.get("/")
        def query(session: Session = Depends(get_session)):
            return session.scalar(select(func.current_database()))

        async with probe.router.lifespan_context(probe):
            transport = httpx.ASGITransport(app=probe)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/")
                assert response.status_code == 200
                assert response.json() == (os.getenv("POSTGRES_DB") or "endfield")

        assert not hasattr(probe.state, "session_factory")

    asyncio.run(check_database())
