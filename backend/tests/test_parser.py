from pathlib import Path

import pandas as pd
from app.core.config import PROJECT_ROOT
from app.ingestion.parser import load_hosts, load_mods, load_tsar_details, parse_timestamp_ms


def test_parse_timestamp_ms_to_shanghai_time() -> None:
    parsed = parse_timestamp_ms(pd.Series([1782835200000]))
    assert parsed.iloc[0].strftime("%Y-%m-%d %H:%M:%S") == "2026-07-01 00:00:00"


def test_load_source_files() -> None:
    data_dir = Path(PROJECT_ROOT / "data")
    hosts = load_hosts(data_dir)
    mods = load_mods(data_dir)
    details = load_tsar_details(data_dir)

    assert len(hosts) == 20
    assert len(mods) == 55
    assert {"ts", "hostid", "type", "mod", "value", "tag", "collected_at"}.issubset(details.columns)
    assert details["value"].notna().all()
