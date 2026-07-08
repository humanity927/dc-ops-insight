"""Initial schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-08
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "host_detail",
        sa.Column("hostid", sa.String(length=32), nullable=False),
        sa.Column("hostname", sa.String(length=128), nullable=False),
        sa.Column("owner", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=64), nullable=False),
        sa.Column("location1", sa.String(length=32), nullable=False),
        sa.Column("location2", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("hostid"),
        sa.UniqueConstraint("hostname"),
    )
    op.create_table(
        "mod_detail",
        sa.Column("mod", sa.String(length=64), nullable=False),
        sa.Column("type", sa.String(length=16), nullable=False),
        sa.Column("desc", sa.String(length=128), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=True),
        sa.Column("tag", sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint("mod"),
    )
    op.create_index("ix_mod_detail_type", "mod_detail", ["type"])
    op.create_index("ix_mod_detail_tag", "mod_detail", ["tag"])
    op.create_table(
        "tsar_detail",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("ts", sa.BigInteger(), nullable=False),
        sa.Column("collected_at", sa.DateTime(), nullable=False),
        sa.Column("hostid", sa.String(length=32), nullable=False),
        sa.Column("type", sa.String(length=16), nullable=False),
        sa.Column("mod", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("tag", sa.String(length=64), nullable=False),
        sa.ForeignKeyConstraint(["hostid"], ["host_detail.hostid"]),
        sa.ForeignKeyConstraint(["mod"], ["mod_detail.mod"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ts", "hostid", "type", "mod", name="uq_tsar_unique_sample"),
    )
    op.create_index("ix_tsar_detail_collected_at", "tsar_detail", ["collected_at"])
    op.create_index("ix_tsar_detail_type", "tsar_detail", ["type"])
    op.create_index("ix_tsar_detail_tag", "tsar_detail", ["tag"])
    op.create_index("ix_tsar_host_time", "tsar_detail", ["hostid", "collected_at"])
    op.create_index("ix_tsar_mod_time", "tsar_detail", ["mod", "collected_at"])
    op.create_index("ix_tsar_tag_time", "tsar_detail", ["tag", "collected_at"])
    op.create_table(
        "metric_hourly_summary",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("bucket_time", sa.DateTime(), nullable=False),
        sa.Column("hostid", sa.String(length=32), nullable=False),
        sa.Column("type", sa.String(length=16), nullable=False),
        sa.Column("mod", sa.String(length=64), nullable=False),
        sa.Column("tag", sa.String(length=64), nullable=False),
        sa.Column("sample_count", sa.Integer(), nullable=False),
        sa.Column("avg_value", sa.Float(), nullable=False),
        sa.Column("max_value", sa.Float(), nullable=False),
        sa.Column("min_value", sa.Float(), nullable=False),
        sa.Column("p95_value", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("bucket_time", "hostid", "type", "mod", "tag", name="uq_metric_hourly_bucket"),
    )
    op.create_index("ix_metric_hourly_summary_bucket_time", "metric_hourly_summary", ["bucket_time"])
    op.create_table(
        "metric_daily_summary",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("bucket_date", sa.Date(), nullable=False),
        sa.Column("hostid", sa.String(length=32), nullable=False),
        sa.Column("type", sa.String(length=16), nullable=False),
        sa.Column("mod", sa.String(length=64), nullable=False),
        sa.Column("tag", sa.String(length=64), nullable=False),
        sa.Column("sample_count", sa.Integer(), nullable=False),
        sa.Column("avg_value", sa.Float(), nullable=False),
        sa.Column("max_value", sa.Float(), nullable=False),
        sa.Column("min_value", sa.Float(), nullable=False),
        sa.Column("p95_value", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("bucket_date", "hostid", "type", "mod", "tag", name="uq_metric_daily_bucket"),
    )
    op.create_index("ix_metric_daily_summary_bucket_date", "metric_daily_summary", ["bucket_date"])


def downgrade() -> None:
    op.drop_table("metric_daily_summary")
    op.drop_table("metric_hourly_summary")
    op.drop_table("tsar_detail")
    op.drop_table("mod_detail")
    op.drop_table("host_detail")
