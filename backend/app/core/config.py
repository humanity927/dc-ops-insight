from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DC OpsInsight"
    app_name_cn: str = "智维数据中心运行大屏"
    environment: str = "development"
    api_prefix: str = "/api"

    data_dir: Path = Field(default=PROJECT_ROOT / "data")
    log_dir: Path = Field(default=PROJECT_ROOT / "logs")
    runtime_dir: Path = Field(default=PROJECT_ROOT / "runtime")
    database_url: str = Field(
        default="mysql+pymysql://dc_ops:dc_ops_password@127.0.0.1:3307/dc_ops_insight?charset=utf8mb4",
        description="MySQL 8 connection URL. Tests may override it with SQLite.",
    )
    auto_ingest: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    mysql_database: str = "dc_ops_insight"
    mysql_user: str = "dc_ops"
    mysql_password: str = "dc_ops_password"
    mysql_root_password: str = "dc_ops_root_password"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    def model_post_init(self, __context: Any) -> None:
        for attr in ("data_dir", "log_dir", "runtime_dir"):
            value = getattr(self, attr)
            if not value.is_absolute():
                setattr(self, attr, (PROJECT_ROOT / value).resolve())


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.log_dir.mkdir(parents=True, exist_ok=True)
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    return settings
