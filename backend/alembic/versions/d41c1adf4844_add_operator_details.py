"""add_operator_details

Revision ID: d41c1adf4844
Revises: e165106788b4
Create Date: 2026-12-23 19:34:38.842151

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'd41c1adf4844'
down_revision: Union[str, Sequence[str], None] = 'e165106788b4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('operator_localizations',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('operator_version_id', sa.Uuid(), nullable=False),
        sa.Column('locale', sa.Text(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("btrim(locale) <> ''", name='ck_operator_localizations_locale_not_blank'),
        sa.CheckConstraint("btrim(name) <> ''", name='ck_operator_localizations_name_not_blank'),
        sa.ForeignKeyConstraint(['operator_version_id'], ['operator_versions.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('operator_version_id', 'locale', name='uq_operator_localizations_version_locale')
    )
    op.create_index('ix_operator_localizations_locale_name', 'operator_localizations', ['locale', 'name'], unique=False)
    op.create_table('operator_stats',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('operator_version_id', sa.Uuid(), nullable=False),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('hp', sa.Numeric(), nullable=True),
        sa.Column('atk', sa.Numeric(), nullable=True),
        sa.Column('def', sa.Numeric(), nullable=True),
        sa.Column('extra', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('level >= 1', name='ck_operator_stats_level_positive'),
        sa.ForeignKeyConstraint(['operator_version_id'], ['operator_versions.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('operator_version_id', 'level', name='uq_operator_stats_version_level')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('operator_stats')
    op.drop_index('ix_operator_localizations_locale_name', table_name='operator_localizations')
    op.drop_table('operator_localizations')
