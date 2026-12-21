import os
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from sqlalchemy import URL, Engine, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from starlette.concurrency import run_in_threadpool


class Base(DeclarativeBase):
    """Shared SQLAlchemy metadata for application tables and migrations."""


def database_url() -> URL:
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("POSTGRES_USER") or "endfield",
        password=os.getenv("POSTGRES_PASSWORD"),
        host="127.0.0.1",
        port=int(os.getenv("POSTGRES_PORT") or "5432"),
        database=os.getenv("POSTGRES_DB") or "endfield",
    )


def _connect(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(select(1)).scalar_one()


@asynccontextmanager
async def database_lifespan(app: FastAPI) -> AsyncIterator[None]:
    engine = create_engine(
        database_url(),
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
    try:
        await run_in_threadpool(_connect, engine)
        app.state.session_factory = sessionmaker(bind=engine)
        try:
            yield
        finally:
            del app.state.session_factory
    finally:
        await run_in_threadpool(engine.dispose)


def get_session(request: Request) -> Iterator[Session]:
    """Provide one session per request. Callers own transaction commits."""
    with request.app.state.session_factory() as session:
        yield session
