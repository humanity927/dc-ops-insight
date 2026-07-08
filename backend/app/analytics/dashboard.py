from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import HostDetail, ModDetail, TsarDetail


@dataclass
class DataFrames:
    hosts: pd.DataFrame
    mods: pd.DataFrame
    details: pd.DataFrame


def _load_frames(db: Session) -> DataFrames:
    host_rows = db.execute(
        select(
            HostDetail.hostid,
            HostDetail.hostname,
            HostDetail.owner,
            HostDetail.model,
            HostDetail.location1,
            HostDetail.location2,
        )
    ).all()
    mod_rows = db.execute(
        select(ModDetail.mod, ModDetail.type, ModDetail.description, ModDetail.unit, ModDetail.tag)
    ).all()
    detail_rows = db.execute(
        select(
            TsarDetail.ts,
            TsarDetail.collected_at,
            TsarDetail.hostid,
            TsarDetail.type,
            TsarDetail.mod,
            TsarDetail.value,
            TsarDetail.tag,
        )
    ).all()

    hosts = pd.DataFrame(host_rows, columns=["hostid", "hostname", "owner", "model", "location1", "location2"])
    mods = pd.DataFrame(mod_rows, columns=["mod", "type", "description", "unit", "tag"])
    details = pd.DataFrame(detail_rows, columns=["ts", "collected_at", "hostid", "type", "mod", "value", "tag"])
    if not details.empty:
        details["collected_at"] = pd.to_datetime(details["collected_at"])
    return DataFrames(hosts=hosts, mods=mods, details=details)


def _distribution(frame: pd.DataFrame, column: str) -> list[dict[str, Any]]:
    if frame.empty:
        return []
    return [
        {"name": str(row[column]), "value": int(row["count"])}
        for _, row in frame.groupby(column)
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .iterrows()
    ]


def _latest_window(details: pd.DataFrame, hours: int = 24) -> pd.DataFrame:
    if details.empty:
        return details
    latest = details["collected_at"].max()
    return details[details["collected_at"] >= latest - pd.Timedelta(hours=hours)]


def _series_from_group(frame: pd.DataFrame, mod: str | None = None, tag: str | None = None) -> list[dict[str, Any]]:
    working = frame.copy()
    if mod:
        working = working[working["mod"] == mod]
    if tag:
        working = working[working["tag"] == tag]
    if working.empty:
        return []
    working["bucket"] = working["collected_at"].dt.floor("h")
    grouped = working.groupby("bucket", as_index=False)["value"].mean().tail(48)
    return [
        {"time": row["bucket"].strftime("%m-%d %H:%M"), "value": round(float(row["value"]), 2)}
        for _, row in grouped.iterrows()
    ]


def _calculate_alerts(details: pd.DataFrame, hosts: pd.DataFrame, limit: int = 12) -> list[dict[str, Any]]:
    if details.empty:
        return []
    host_map = hosts.set_index("hostid").to_dict(orient="index") if not hosts.empty else {}
    recent = _latest_window(details, 72)
    rules = [
        (recent["mod"].eq("cpu_usage") & recent["value"].gt(80), "critical", "CPU 使用率超过 80%"),
        (recent["tag"].eq("disk_util_percent") & recent["value"].gt(85), "critical", "磁盘使用率超过 85%"),
        (recent["tag"].eq("disk_latency_ms") & recent["value"].gt(20), "warning", "磁盘 I/O 等待过高"),
        (recent["mod"].isin(["net_in", "net_out"]) & recent["value"].gt(450), "warning", "网络吞吐出现尖峰"),
    ]
    alerts: list[dict[str, Any]] = []
    for mask, level, message in rules:
        for _, row in recent[mask].sort_values("collected_at", ascending=False).head(limit).iterrows():
            host = host_map.get(row["hostid"], {})
            alerts.append(
                {
                    "time": row["collected_at"].strftime("%m-%d %H:%M"),
                    "hostid": row["hostid"],
                    "hostname": host.get("hostname", row["hostid"]),
                    "room": host.get("location1", "-"),
                    "level": level,
                    "message": f"{message}：{row['mod']} = {float(row['value']):.2f}",
                }
            )
    alerts.sort(key=lambda item: item["time"], reverse=True)
    return alerts[:limit]


def _host_scores(details: pd.DataFrame, hosts: pd.DataFrame, alerts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if hosts.empty:
        return []
    latest = _latest_window(details, 24)
    alert_counts = pd.Series([alert["hostid"] for alert in alerts]).value_counts().to_dict() if alerts else {}
    rows: list[dict[str, Any]] = []
    for _, host in hosts.iterrows():
        host_metrics = latest[latest["hostid"] == host["hostid"]]
        cpu = host_metrics.loc[host_metrics["mod"] == "cpu_usage", "value"].mean()
        disk = host_metrics.loc[host_metrics["tag"] == "disk_util_percent", "value"].mean()
        latency = host_metrics.loc[host_metrics["tag"] == "disk_latency_ms", "value"].mean()
        net = host_metrics.loc[host_metrics["mod"].isin(["net_in", "net_out"]), "value"].mean()
        penalty = 0.0
        if pd.notna(cpu):
            penalty += max(float(cpu) - 60, 0) * 0.35
        if pd.notna(disk):
            penalty += max(float(disk) - 60, 0) * 0.3
        if pd.notna(latency):
            penalty += max(float(latency) - 10, 0) * 0.7
        if pd.notna(net):
            penalty += max(float(net) - 300, 0) * 0.04
        penalty += alert_counts.get(host["hostid"], 0) * 3
        score = max(35.0, min(99.0, 100 - penalty))
        status = "critical" if score < 70 else "warning" if score < 85 else "healthy"
        rows.append(
            {
                "hostid": host["hostid"],
                "hostname": host["hostname"],
                "room": host["location1"],
                "rack": host["location2"],
                "model": host["model"],
                "score": round(score, 1),
                "risk": round(100 - score, 1),
                "status": status,
            }
        )
    return sorted(rows, key=lambda item: item["score"])


def build_dashboard(db: Session) -> dict[str, Any]:
    frames = _load_frames(db)
    hosts, mods, details = frames.hosts, frames.mods, frames.details
    settings = get_settings()
    alerts = _calculate_alerts(details, hosts)
    host_scores = _host_scores(details, hosts, alerts)
    healthy_count = sum(1 for item in host_scores if item["status"] == "healthy")
    health_score = round(sum(item["score"] for item in host_scores) / len(host_scores), 1) if host_scores else 0

    latest_24h = _latest_window(details, 24)
    disk_io = (
        latest_24h[latest_24h["mod"].str.endswith(("_read", "_write"), na=False)]
        if not latest_24h.empty
        else latest_24h
    )
    disk_top = []
    if not disk_io.empty:
        disk_pivot = (
            disk_io.assign(direction=disk_io["mod"].str.extract(r"_(read|write)$")[0])
            .groupby(["hostid", "direction"], as_index=False)["value"]
            .mean()
            .pivot(index="hostid", columns="direction", values="value")
            .fillna(0)
        )
        disk_pivot["total"] = disk_pivot.sum(axis=1)
        for hostid, row in disk_pivot.sort_values("total", ascending=False).head(10).iterrows():
            disk_top.append(
                {
                    "hostid": hostid,
                    "read": round(float(row.get("read", 0)), 2),
                    "write": round(float(row.get("write", 0)), 2),
                }
            )

    trend = {
        "cpu": _series_from_group(details, mod="cpu_usage"),
        "memory": _series_from_group(details, mod="mem_used"),
        "disk": _series_from_group(details, tag="disk_util_percent"),
    }
    network = {
        "inbound": _series_from_group(details, mod="net_in"),
        "outbound": _series_from_group(details, mod="net_out"),
    }

    return {
        "project": {"name": settings.app_name, "name_cn": settings.app_name_cn},
        "overview": {
            "host_total": int(len(hosts)),
            "online_hosts": int(len(hosts)),
            "metric_total": int(len(mods)),
            "sample_total": int(len(details)),
            "alert_total": int(len(alerts)),
            "health_score": health_score,
            "healthy_hosts": healthy_count,
            "latest_time": details["collected_at"].max().strftime("%Y-%m-%d %H:%M:%S") if not details.empty else "-",
        },
        "room_distribution": _distribution(hosts, "location1"),
        "model_distribution": _distribution(hosts, "model"),
        "trend": trend,
        "network": network,
        "disk_top": disk_top,
        "risk_ranking": sorted(host_scores, key=lambda item: item["risk"], reverse=True)[:10],
        "host_matrix": sorted(host_scores, key=lambda item: item["hostid"]),
        "alerts": alerts,
    }


def build_overview(db: Session) -> dict[str, Any]:
    return build_dashboard(db)["overview"]
