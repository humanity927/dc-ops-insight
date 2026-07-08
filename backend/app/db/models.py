from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class HostDetail(Base):
    __tablename__ = "host_detail"

    hostid: Mapped[str] = mapped_column(String(32), primary_key=True)
    hostname: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    owner: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(64), nullable=False)
    location1: Mapped[str] = mapped_column(String(32), nullable=False)
    location2: Mapped[str] = mapped_column(String(32), nullable=False)

    metrics: Mapped[list["TsarDetail"]] = relationship(back_populates="host")


class ModDetail(Base):
    __tablename__ = "mod_detail"

    mod: Mapped[str] = mapped_column(String(64), primary_key=True)
    type: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    description: Mapped[str] = mapped_column("desc", String(128), nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=True)
    tag: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    metrics: Mapped[list["TsarDetail"]] = relationship(back_populates="metric")


class TsarDetail(Base):
    __tablename__ = "tsar_detail"
    __table_args__ = (
        UniqueConstraint("ts", "hostid", "type", "mod", name="uq_tsar_unique_sample"),
        Index("ix_tsar_host_time", "hostid", "collected_at"),
        Index("ix_tsar_mod_time", "mod", "collected_at"),
        Index("ix_tsar_tag_time", "tag", "collected_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[int] = mapped_column(BigInteger, nullable=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    hostid: Mapped[str] = mapped_column(ForeignKey("host_detail.hostid"), nullable=False)
    type: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    mod: Mapped[str] = mapped_column(ForeignKey("mod_detail.mod"), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    tag: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    host: Mapped[HostDetail] = relationship(back_populates="metrics")
    metric: Mapped[ModDetail] = relationship(back_populates="metrics")


class MetricHourlySummary(Base):
    __tablename__ = "metric_hourly_summary"
    __table_args__ = (
        UniqueConstraint(
            "bucket_time",
            "hostid",
            "type",
            "mod",
            "tag",
            name="uq_metric_hourly_bucket",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bucket_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    hostid: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    type: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    mod: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    tag: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    sample_count: Mapped[int] = mapped_column(Integer, nullable=False)
    avg_value: Mapped[float] = mapped_column(Float, nullable=False)
    max_value: Mapped[float] = mapped_column(Float, nullable=False)
    min_value: Mapped[float] = mapped_column(Float, nullable=False)
    p95_value: Mapped[float] = mapped_column(Float, nullable=False)


class MetricDailySummary(Base):
    __tablename__ = "metric_daily_summary"
    __table_args__ = (
        UniqueConstraint(
            "bucket_date",
            "hostid",
            "type",
            "mod",
            "tag",
            name="uq_metric_daily_bucket",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bucket_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    hostid: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    type: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    mod: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    tag: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    sample_count: Mapped[int] = mapped_column(Integer, nullable=False)
    avg_value: Mapped[float] = mapped_column(Float, nullable=False)
    max_value: Mapped[float] = mapped_column(Float, nullable=False)
    min_value: Mapped[float] = mapped_column(Float, nullable=False)
    p95_value: Mapped[float] = mapped_column(Float, nullable=False)
