import os
from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

from app.core.database import database_url

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_compose_and_env_example_contract():
    compose_text = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    env_example_text = (REPO_ROOT / ".env.example").read_text(encoding="utf-8")

    assert "image: postgres:17-alpine" in compose_text
    assert '127.0.0.1:${POSTGRES_PORT:-5432}:5432' in compose_text
    assert "pgdata:/var/lib/postgresql/data" in compose_text
    assert "pg_isready" in compose_text
    assert "- POSTGRES_PASSWORD" in compose_text
    assert "POSTGRES_PASSWORD=" not in compose_text
    assert "POSTGRES_PASSWORD:-" not in compose_text

    env_lines = {
        line.split("=", 1)[0]: line.split("=", 1)[1]
        for line in env_example_text.splitlines()
        if line and not line.lstrip().startswith("#") and "=" in line
    }
    for key in ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PORT", "POSTGRES_PASSWORD"):
        assert key in env_lines
    assert env_lines["POSTGRES_PASSWORD"] == ""


def test_connects_to_postgres_via_environment_variables():
    expected_db = os.getenv("POSTGRES_DB") or "endfield"
    expected_user = os.getenv("POSTGRES_USER") or "endfield"

    engine = create_engine(database_url(), poolclass=NullPool, hide_parameters=True)
    try:
        with engine.connect() as connection:
            db_name, user_name, version_num = connection.execute(
                text(
                    "SELECT current_database(), current_user, "
                    "current_setting('server_version_num')::int"
                )
            ).one()
            assert db_name == expected_db
            assert user_name == expected_user
            assert version_num >= 170000
    finally:
        engine.dispose()


def test_committed_data_persists_across_connections():
    schema = f"test_compose_persist_{uuid4().hex}"
    sentinel = f"ok-{uuid4().hex}"
    engine = create_engine(database_url(), poolclass=NullPool, hide_parameters=True)
    try:
        with engine.begin() as writer:
            writer.exec_driver_sql(f"CREATE SCHEMA {schema}")
            writer.exec_driver_sql(
                f"CREATE TABLE {schema}.probe (id INT PRIMARY KEY, marker TEXT NOT NULL)"
            )
            writer.execute(
                text(f"INSERT INTO {schema}.probe (id, marker) VALUES (1, :marker)"),
                {"marker": sentinel},
            )

        with engine.connect() as reader:
            actual = reader.execute(
                text(f"SELECT marker FROM {schema}.probe WHERE id = 1")
            ).scalar_one()
            assert actual == sentinel
    finally:
        with engine.begin() as cleaner:
            cleaner.exec_driver_sql(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
        engine.dispose()
