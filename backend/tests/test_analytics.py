from datetime import datetime

from app.analytics.dashboard import build_dashboard
from app.db.models import HostDetail, ModDetail, TsarDetail


def test_dashboard_analytics_builds_health_and_alerts(db_session) -> None:
    db_session.add(
        HostDetail(
            hostid="host001",
            hostname="server-001.hismartlab.cn",
            owner="张三",
            model="Dell R750",
            location1="A机房",
            location2="机柜01",
        )
    )
    db_session.add_all(
        [
            ModDetail(mod="cpu_usage", type="pref", description="CPU综合使用率", unit="%", tag="cpu_percent"),
            ModDetail(mod="sda_util", type="disk", description="磁盘A使用率", unit="%", tag="disk_util_percent"),
            ModDetail(mod="net_in", type="pref", description="网络入站带宽", unit="MB/s", tag="net_speed_mb"),
        ]
    )
    db_session.add_all(
        [
            TsarDetail(
                ts=1782835200000,
                collected_at=datetime(2026, 7, 1, 0, 0, 0),
                hostid="host001",
                type="pref",
                mod="cpu_usage",
                value=91.0,
                tag="cpu_percent",
            ),
            TsarDetail(
                ts=1782835200001,
                collected_at=datetime(2026, 7, 1, 1, 0, 0),
                hostid="host001",
                type="disk",
                mod="sda_util",
                value=88.0,
                tag="disk_util_percent",
            ),
            TsarDetail(
                ts=1782835200002,
                collected_at=datetime(2026, 7, 1, 2, 0, 0),
                hostid="host001",
                type="pref",
                mod="net_in",
                value=500.0,
                tag="net_speed_mb",
            ),
        ]
    )
    db_session.commit()

    payload = build_dashboard(db_session)

    assert payload["overview"]["host_total"] == 1
    assert payload["overview"]["alert_total"] >= 1
    assert payload["host_matrix"][0]["status"] in {"warning", "critical"}
