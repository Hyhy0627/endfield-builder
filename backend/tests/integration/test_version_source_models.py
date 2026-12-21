import uuid
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.database import database_url
from app.models import DataSource, GameVersion, SyncRun

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


@contextmanager
def migrated_private_schema():
    """Tạo schema tạm trong transaction không commit và áp dụng Alembic lên head."""
    config = Config(str(ALEMBIC_INI))
    engine = create_engine(database_url(), poolclass=NullPool, hide_parameters=True)
    try:
        with engine.connect() as connection:
            schema = f"test_v21_{uuid.uuid4().hex}"
            connection.exec_driver_sql(f"CREATE SCHEMA {schema}")
            connection.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
            yield connection, config, schema
    finally:
        engine.dispose()


def test_creates_and_reads_game_version_data_source_and_sync_run():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            version = GameVersion(
                version_code="sample-0.1",
                release_date=date(2026, 12, 21),
                is_sample=True,
            )
            source = DataSource(
                name="sample-seed",
                kind="seed",
                url=None,
                terms_note="Dữ liệu mẫu nội bộ theo D1",
                verified_at=datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc),
            )
            session.add_all([version, source])
            session.flush()

            run = SyncRun(
                data_source_id=source.id,
                game_version_id=version.id,
                status="completed",
                records_read=10,
                records_written=10,
                finished_at=datetime(2026, 12, 21, 10, 5, tzinfo=timezone.utc),
            )
            session.add(run)
            session.flush()

            loaded = session.scalar(select(SyncRun).where(SyncRun.id == run.id))
            assert loaded is not None
            assert isinstance(loaded.id, uuid.UUID)
            assert loaded.started_at.tzinfo is not None
            assert loaded.records_read == 10
            assert loaded.records_written == 10
            assert loaded.data_source.name == "sample-seed"
            assert loaded.game_version is not None
            assert loaded.game_version.version_code == "sample-0.1"
            assert loaded.game_version.status == "active"
            assert loaded.game_version.is_sample is True
            assert loaded.game_version.created_at.tzinfo is not None


def test_unique_constraints_reject_duplicate_version_code_and_source_name():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            session.add(GameVersion(version_code="sample-0.1", is_sample=True))
            session.add(DataSource(name="sample-seed", kind="seed"))
            session.flush()

            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(GameVersion(version_code="sample-0.1", is_sample=False))
                    session.flush()

            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(DataSource(name="sample-seed", kind="manual_import"))
                    session.flush()


def test_check_constraints_and_fk_rules():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            version = GameVersion(version_code="sample-0.2", is_sample=True)
            source = DataSource(name="sample-seed", kind="seed")
            session.add_all([version, source])
            session.flush()

            # Lô lỗi trước khi tạo phiên bản vẫn ghi được sync_run với game_version_id=None
            failed_run = SyncRun(
                data_source_id=source.id,
                game_version_id=None,
                status="failed",
                error_summary="Thiếu trường bắt buộc ở dòng 1",
            )
            session.add(failed_run)
            session.flush()
            assert failed_run.records_read == 0
            assert failed_run.records_written == 0

            # Kiểm tra CHECK không âm và không rỗng
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        SyncRun(
                            data_source_id=source.id,
                            status="failed",
                            records_read=-1,
                        )
                    )
                    session.flush()

            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        SyncRun(
                            data_source_id=source.id,
                            status="failed",
                            records_written=-1,
                        )
                    )
                    session.flush()

            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(GameVersion(version_code="   ", is_sample=True))
                    session.flush()

            # Kiểm tra FK từ chối data_source_id không tồn tại
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        SyncRun(
                            data_source_id=uuid.uuid4(),
                            status="failed",
                        )
                    )
                    session.flush()

            # Kiểm tra ON DELETE RESTRICT bảo vệ nguồn đang được sync_run tham chiếu
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.delete(source)
                    session.flush()


def test_sync_run_indexes_and_downgrade_drop_tables():
    with migrated_private_schema() as (connection, config, schema):
        index_names = {
            row[0]
            for row in connection.execute(
                text(
                    "SELECT indexname FROM pg_indexes "
                    "WHERE schemaname = :schema AND tablename = 'sync_runs'"
                ),
                {"schema": schema},
            )
        }
        assert {
            "ix_sync_runs_data_source_id",
            "ix_sync_runs_game_version_id",
            "ix_sync_runs_started_at",
        }.issubset(index_names)

        command.downgrade(config, "3d165599b720")
        tables_after_downgrade = set(inspect(connection).get_table_names(schema=schema))
        assert {"game_versions", "data_sources", "sync_runs"}.isdisjoint(
            tables_after_downgrade
        )
