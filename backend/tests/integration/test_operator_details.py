from decimal import Decimal

import pytest
from alembic import command
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Operator, OperatorLocalization, OperatorStat, OperatorVersion
from test_operator_models import _seed_versions_and_source, migrated_private_schema


@pytest.fixture
def versions():
    with migrated_private_schema() as (connection, _, _), Session(connection) as session:
        first, second, source = _seed_versions_and_source(session)
        operator = Operator(external_id="sample_op_01", first_seen_version_id=first.id)
        rows = [
            OperatorVersion(
                operator=operator, game_version=version, data_source=source,
                rarity=6, element="sample_element_a", profession="sample_role_a",
                weapon_type="sample_weapon_a",
            )
            for version in (first, second)
        ]
        session.add_all(rows)
        session.flush()
        yield session, rows[0].id, rows[1].id


def test_locale_is_unique_only_within_one_version(versions):
    session, first, second = versions
    for version, locale in [(first, "vi"), (first, "en"), (second, "vi")]:
        session.add(OperatorLocalization(
            operator_version_id=version, locale=locale, name="sample_op_01"
        ))
    session.flush()
    with pytest.raises(IntegrityError) as error:
        session.add(OperatorLocalization(operator_version_id=first, locale="vi", name="duplicate"))
        session.flush()
    assert error.value.orig.diag.constraint_name == "uq_operator_localizations_version_locale"


def test_stat_round_trip_and_unique_level_per_version(versions):
    session, first, second = versions
    row = OperatorStat(operator_version_id=first, level=1, defense=Decimal("1.25"),
                       extra={"sample": True})
    session.add_all([row, OperatorStat(operator_version_id=first, level=2),
                     OperatorStat(operator_version_id=second, level=1)])
    session.flush()
    session.refresh(row)
    assert row.defense == Decimal("1.25")
    assert row.extra == {"sample": True}
    assert row.hp is None
    with pytest.raises(IntegrityError) as error:
        session.add(OperatorStat(operator_version_id=first, level=1))
        session.flush()
    assert error.value.orig.diag.constraint_name == "uq_operator_stats_version_level"


@pytest.mark.parametrize("level", [0, -1])
def test_rejects_nonpositive_levels(versions, level):
    session, first, _ = versions
    with pytest.raises(IntegrityError) as error:
        session.add(OperatorStat(operator_version_id=first, level=level))
        session.flush()
    assert error.value.orig.diag.constraint_name == "ck_operator_stats_level_positive"


def test_downgrade_preserves_operator_versions():
    with migrated_private_schema() as (connection, config, schema):
        command.downgrade(config, "e165106788b4")
        tables = inspect(connection).get_table_names(schema=schema)
        assert "operator_versions" in tables
        assert {"operator_localizations", "operator_stats"}.isdisjoint(tables)
