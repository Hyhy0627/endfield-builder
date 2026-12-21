import uuid
from contextlib import contextmanager
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.database import database_url
from app.models import DataSource, GameVersion, Operator, OperatorVersion

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


@contextmanager
def migrated_private_schema():
    """Tạo schema tạm trong transaction không commit và áp dụng Alembic lên head."""
    config = Config(str(ALEMBIC_INI))
    engine = create_engine(database_url(), poolclass=NullPool, hide_parameters=True)
    try:
        with engine.connect() as connection:
            schema = f"test_v22_{uuid.uuid4().hex}"
            connection.exec_driver_sql(f"CREATE SCHEMA {schema}")
            connection.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
            yield connection, config, schema
    finally:
        engine.dispose()


def _seed_versions_and_source(session: Session) -> tuple[GameVersion, GameVersion, DataSource]:
    v1 = GameVersion(version_code="sample-0.1", is_sample=True)
    v2 = GameVersion(version_code="sample-0.2", is_sample=True)
    source = DataSource(name="sample-seed", kind="seed")
    session.add_all([v1, v2, source])
    session.flush()
    return v1, v2, source


def test_creates_operator_and_multiple_versions_across_game_versions():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            v1, v2, source = _seed_versions_and_source(session)

            operator = Operator(external_id="sample_op_01", first_seen_version_id=v1.id)
            session.add(operator)
            session.flush()

            ov1 = OperatorVersion(
                operator_id=operator.id,
                game_version_id=v1.id,
                data_source_id=source.id,
                rarity=6,
                element="sample_element_a",
                profession="sample_role_a",
                weapon_type="sample_weapon_a",
            )
            ov2 = OperatorVersion(
                operator_id=operator.id,
                game_version_id=v2.id,
                data_source_id=source.id,
                rarity=6,
                element="sample_element_a",
                profession="sample_role_a",
                weapon_type="sample_weapon_a",
                availability="removed",
            )
            session.add_all([ov1, ov2])
            session.flush()

            loaded_v1 = session.scalar(
                select(OperatorVersion).where(OperatorVersion.id == ov1.id)
            )
            loaded_v2 = session.scalar(
                select(OperatorVersion).where(OperatorVersion.id == ov2.id)
            )
            assert loaded_v1 is not None and loaded_v2 is not None
            assert loaded_v1.availability == "active"
            assert loaded_v2.availability == "removed"
            assert loaded_v1.operator.external_id == "sample_op_01"
            assert loaded_v1.operator.first_seen_version.version_code == "sample-0.1"
            assert loaded_v1.created_at.tzinfo is not None
            assert loaded_v1.operator.created_at.tzinfo is not None


def test_unique_constraints_on_external_id_and_operator_game_version():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            v1, _, source = _seed_versions_and_source(session)

            op = Operator(external_id="sample_op_01", first_seen_version_id=v1.id)
            session.add(op)
            session.flush()

            # Trùng external_id toàn cục -> IntegrityError
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(Operator(external_id="sample_op_01", first_seen_version_id=v1.id))
                    session.flush()

            session.add(
                OperatorVersion(
                    operator_id=op.id,
                    game_version_id=v1.id,
                    data_source_id=source.id,
                    rarity=5,
                    element="sample_element_a",
                    profession="sample_role_a",
                    weapon_type="sample_weapon_a",
                )
            )
            session.flush()

            # Trùng cặp (operator_id, game_version_id) -> IntegrityError
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        OperatorVersion(
                            operator_id=op.id,
                            game_version_id=v1.id,
                            data_source_id=source.id,
                            rarity=6,
                            element="sample_element_b",
                            profession="sample_role_b",
                            weapon_type="sample_weapon_b",
                        )
                    )
                    session.flush()


def test_check_constraints_and_fk_restrict_on_operator_tables():
    with migrated_private_schema() as (connection, _, _):
        with Session(bind=connection) as session:
            v1, _, source = _seed_versions_and_source(session)

            # external_id rỗng hoặc có dấu cách
            for bad_id in ("   ", "sample op 01"):
                with pytest.raises(IntegrityError):
                    with session.begin_nested():
                        session.add(Operator(external_id=bad_id, first_seen_version_id=v1.id))
                        session.flush()

            op = Operator(external_id="sample_op_02", first_seen_version_id=v1.id)
            session.add(op)
            session.flush()

            # availability không hợp lệ
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        OperatorVersion(
                            operator_id=op.id,
                            game_version_id=v1.id,
                            data_source_id=source.id,
                            rarity=5,
                            element="sample_element_a",
                            profession="sample_role_a",
                            weapon_type="sample_weapon_a",
                            availability="unknown",
                        )
                    )
                    session.flush()

            # rarity <= 0
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        OperatorVersion(
                            operator_id=op.id,
                            game_version_id=v1.id,
                            data_source_id=source.id,
                            rarity=0,
                            element="sample_element_a",
                            profession="sample_role_a",
                            weapon_type="sample_weapon_a",
                        )
                    )
                    session.flush()

            # trường phân loại rỗng
            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.add(
                        OperatorVersion(
                            operator_id=op.id,
                            game_version_id=v1.id,
                            data_source_id=source.id,
                            rarity=5,
                            element="   ",
                            profession="sample_role_a",
                            weapon_type="sample_weapon_a",
                        )
                    )
                    session.flush()

            # Ghi bản ghi hợp lệ rồi kiểm tra ON DELETE RESTRICT bảo vệ catalog
            session.add(
                OperatorVersion(
                    operator_id=op.id,
                    game_version_id=v1.id,
                    data_source_id=source.id,
                    rarity=5,
                    element="sample_element_a",
                    profession="sample_role_a",
                    weapon_type="sample_weapon_a",
                )
            )
            session.flush()

            with pytest.raises(IntegrityError):
                with session.begin_nested():
                    session.delete(op)
                    session.flush()


def test_operator_indexes_and_downgrade_to_2_1():
    with migrated_private_schema() as (connection, config, schema):
        op_indexes = {
            row[0]
            for row in connection.execute(
                text(
                    "SELECT indexname FROM pg_indexes "
                    "WHERE schemaname = :schema AND tablename = 'operators'"
                ),
                {"schema": schema},
            )
        }
        assert "ix_operators_first_seen_version_id" in op_indexes

        ov_indexes = {
            row[0]
            for row in connection.execute(
                text(
                    "SELECT indexname FROM pg_indexes "
                    "WHERE schemaname = :schema AND tablename = 'operator_versions'"
                ),
                {"schema": schema},
            )
        }
        assert {
            "ix_operator_versions_data_source_id",
            "ix_operator_versions_version_filters",
        }.issubset(ov_indexes)

        command.downgrade(config, "b4eb30e93ab3")
        tables_after = set(inspect(connection).get_table_names(schema=schema))
        assert {"operators", "operator_versions"}.isdisjoint(tables_after)
        assert {"game_versions", "data_sources", "sync_runs"}.issubset(tables_after)
