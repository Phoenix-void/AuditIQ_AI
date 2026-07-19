"""Add intake fields to audits table

Revision ID: 2b3c4d5e6f7a
Revises: 1a2b3c4d5e6f
Create Date: 2026-07-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "2b3c4d5e6f7a"
down_revision = "1a2b3c4d5e6f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("audits", sa.Column("business_objective", sa.Text(), nullable=True))
    op.add_column("audits", sa.Column("primary_bottleneck", sa.Text(), nullable=True))
    op.add_column("audits", sa.Column("industry", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("audits", "industry")
    op.drop_column("audits", "primary_bottleneck")
    op.drop_column("audits", "business_objective")
