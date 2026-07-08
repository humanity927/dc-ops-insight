from pathlib import Path

import pandas as pd

SHANGHAI_TZ = "Asia/Shanghai"


def read_tab_file(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", encoding="utf-8")


def parse_timestamp_ms(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, unit="ms", utc=True).dt.tz_convert(SHANGHAI_TZ).dt.tz_localize(None)


def load_hosts(data_dir: Path) -> pd.DataFrame:
    df = read_tab_file(data_dir / "host_detail.dat")
    required = ["hostid", "hostname", "owner", "model", "location1", "location2"]
    return df[required].drop_duplicates(subset=["hostid"])


def load_mods(data_dir: Path) -> pd.DataFrame:
    df = read_tab_file(data_dir / "mod_detail.dat")
    required = ["mod", "type", "desc", "unit", "tag"]
    df["unit"] = df["unit"].fillna("")
    return df[required].drop_duplicates(subset=["mod"])


def load_tsar_details(data_dir: Path) -> pd.DataFrame:
    frames = [
        read_tab_file(data_dir / "disk_tsar.dat"),
        read_tab_file(data_dir / "pref_tsar.dat"),
    ]
    df = pd.concat(frames, ignore_index=True)
    required = ["ts", "hostid", "type", "mod", "value", "tag"]
    df = df[required].drop_duplicates(subset=["ts", "hostid", "type", "mod"])
    df["ts"] = df["ts"].astype("int64")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])
    df["collected_at"] = parse_timestamp_ms(df["ts"])
    return df


def build_summaries(df: pd.DataFrame, frequency: str) -> pd.DataFrame:
    working = df.copy()
    if frequency == "hour":
        working["bucket_time"] = working["collected_at"].dt.floor("h")
        bucket = "bucket_time"
    elif frequency == "day":
        working["bucket_date"] = working["collected_at"].dt.date
        bucket = "bucket_date"
    else:
        raise ValueError(f"Unsupported frequency: {frequency}")

    grouped = (
        working.groupby([bucket, "hostid", "type", "mod", "tag"], as_index=False)["value"]
        .agg(
            sample_count="count",
            avg_value="mean",
            max_value="max",
            min_value="min",
            p95_value=lambda values: values.quantile(0.95),
        )
        .round({"avg_value": 4, "max_value": 4, "min_value": 4, "p95_value": 4})
    )
    return grouped
