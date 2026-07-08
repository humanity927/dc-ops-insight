from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.analytics.dashboard import build_dashboard, build_overview
from app.db.models import HostDetail
from app.db.session import get_db

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, object]:
    host_count = db.query(HostDetail).count()
    return {"status": "ok", "database": "connected", "hosts": host_count}


@router.get("/overview")
def overview(db: Session = Depends(get_db)) -> dict[str, object]:
    return build_overview(db)


@router.get("/hosts")
def hosts(db: Session = Depends(get_db)) -> list[dict[str, object]]:
    rows = db.query(HostDetail).order_by(HostDetail.hostid).all()
    return [
        {
            "hostid": row.hostid,
            "hostname": row.hostname,
            "owner": row.owner,
            "model": row.model,
            "room": row.location1,
            "rack": row.location2,
        }
        for row in rows
    ]


@router.get("/metrics/trend")
def trend(db: Session = Depends(get_db), mod: str | None = Query(default=None)) -> dict[str, object]:
    dashboard = build_dashboard(db)
    if mod and mod in dashboard["trend"]:
        return {"series": dashboard["trend"][mod]}
    return dashboard["trend"]


@router.get("/metrics/ranking")
def ranking(db: Session = Depends(get_db)) -> list[dict[str, object]]:
    return build_dashboard(db)["risk_ranking"]


@router.get("/metrics/disk-top")
def disk_top(db: Session = Depends(get_db)) -> list[dict[str, object]]:
    return build_dashboard(db)["disk_top"]


@router.get("/metrics/network")
def network(db: Session = Depends(get_db)) -> dict[str, object]:
    return build_dashboard(db)["network"]


@router.get("/alerts")
def alerts(db: Session = Depends(get_db)) -> list[dict[str, object]]:
    return build_dashboard(db)["alerts"]


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)) -> dict[str, object]:
    return build_dashboard(db)
