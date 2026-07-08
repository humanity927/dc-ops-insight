from pathlib import Path

import structlog
from sqlalchemy.orm import Session

from app.db.init_db import init_db
from app.db.models import HostDetail, MetricDailySummary, MetricHourlySummary, ModDetail, TsarDetail
from app.ingestion.parser import build_summaries, load_hosts, load_mods, load_tsar_details

logger = structlog.get_logger(__name__)


def _records(frame):
    return frame.where(frame.notna(), None).to_dict(orient="records")


def clear_imported_data(db: Session) -> None:
    for model in [MetricDailySummary, MetricHourlySummary, TsarDetail, ModDetail, HostDetail]:
        db.query(model).delete()
    db.commit()


def ingest_data(db: Session, data_dir: Path) -> dict[str, int]:
    init_db()
    logger.info("ingestion_started", data_dir=str(data_dir))

    hosts = load_hosts(data_dir)
    mods = load_mods(data_dir)
    details = load_tsar_details(data_dir)
    hourly = build_summaries(details, "hour")
    daily = build_summaries(details, "day")

    clear_imported_data(db)
    db.bulk_insert_mappings(HostDetail.__mapper__, _records(hosts))
    db.bulk_insert_mappings(
        ModDetail.__mapper__,
        [
            {
                "mod": row["mod"],
                "type": row["type"],
                "description": row["desc"],
                "unit": row["unit"],
                "tag": row["tag"],
            }
            for row in _records(mods)
        ],
    )
    db.bulk_insert_mappings(TsarDetail.__mapper__, _records(details))
    db.bulk_insert_mappings(MetricHourlySummary.__mapper__, _records(hourly))
    db.bulk_insert_mappings(MetricDailySummary.__mapper__, _records(daily))
    db.commit()

    result = {
        "hosts": len(hosts),
        "mods": len(mods),
        "details": len(details),
        "hourly_summaries": len(hourly),
        "daily_summaries": len(daily),
    }
    logger.info("ingestion_completed", **result)
    return result
