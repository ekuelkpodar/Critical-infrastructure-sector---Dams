"""sector-neutral encyclopedia tables (topics and entries)

Revision ID: 5e0d4a7b2c11
Revises: d531daae1d3b
Create Date: 2026-12-19 22:00:00
"""
from alembic import op
import sqlalchemy as sa


revision = '5e0d4a7b2c11'
down_revision = 'd531daae1d3b'
branch_labels = None
depends_on = None

_CLASS = "classification in ('public_educational','public_statistical','synthetic','private_organizational','restricted','rejected')"
_STATUS = "status in ('draft','validated','reviewed','approved','published','archived')"


def _content_table(name: str, *extra: sa.Column) -> None:
    op.create_table(name,
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('slug', sa.String(length=120), nullable=False),
        sa.Column('name', sa.String(length=300), nullable=False),
        sa.Column('category', sa.String(length=160), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('extra', sa.JSON(), nullable=False),
        sa.Column('source_refs', sa.JSON(), nullable=False),
        sa.Column('related', sa.JSON(), nullable=False),
        sa.Column('last_verified', sa.Date(), nullable=True),
        *extra,
        sa.Column('sector_id', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('classification', sa.String(length=30), nullable=False),
        sa.CheckConstraint(_CLASS, name=f'ck_{name}_classification'),
        sa.CheckConstraint(_STATUS, name=f'ck_{name}_status'),
        sa.ForeignKeyConstraint(['sector_id'], ['sectors.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table(name, schema=None) as b:
        b.create_index(b.f(f'ix_{name}_category'), ['category'], unique=False)
        b.create_index(b.f(f'ix_{name}_classification'), ['classification'], unique=False)
        b.create_index(b.f(f'ix_{name}_sector_id'), ['sector_id'], unique=False)
        b.create_index(b.f(f'ix_{name}_slug'), ['slug'], unique=True)
        b.create_index(b.f(f'ix_{name}_status'), ['status'], unique=False)


def upgrade() -> None:
    _content_table('encyclopedia_topics')
    _content_table('encyclopedia_entries', sa.Column('synonyms', sa.JSON(), nullable=False), sa.Column('topics', sa.JSON(), nullable=False))


def downgrade() -> None:
    op.drop_table('encyclopedia_entries')
    op.drop_table('encyclopedia_topics')
