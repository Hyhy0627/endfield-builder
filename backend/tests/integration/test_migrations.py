from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from app.core.database import database_url


def test_upgrade_downgrade_on_empty_schema():
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    head = ScriptDirectory.from_config(config).get_current_head()
    assert head is not None

    engine = create_engine(database_url(), poolclass=NullPool)
    with engine.connect() as connection:
        # Keep all DDL inside an uncommitted transaction and a private search path.
        schema = f"test_migration_{uuid4().hex}"
        connection.exec_driver_sql(f"CREATE SCHEMA {schema}")
        connection.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
        config.attributes["connection"] = connection
        state = MigrationContext.configure(connection)
        assert state.get_current_revision() is None
        command.upgrade(config, "head")
        assert state.get_current_revision() == head
        command.downgrade(config, "base")
        assert state.get_current_revision() is None
        command.upgrade(config, "head")
        assert state.get_current_revision() == head
