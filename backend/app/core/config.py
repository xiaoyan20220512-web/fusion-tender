from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str
    app_version: str
    environment: str
    database_url: str
    generated_dir: Path
    source_config_path: Path
    enable_demo_sources: bool
    scheduler_enabled: bool


def _as_bool(value: str | None, *, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    data_dir = Path(os.getenv("TENDERFUSION_DATA_DIR", DATA_DIR)).resolve()
    database_url = os.getenv(
        "TENDERFUSION_DATABASE_URL",
        f"sqlite+aiosqlite:///{(data_dir / 'tenderfusion.db').as_posix()}",
    )
    return Settings(
        app_name="TenderFusion API",
        app_version="0.2.0",
        environment=os.getenv("TENDERFUSION_ENV", "development"),
        database_url=database_url,
        generated_dir=Path(
            os.getenv("TENDERFUSION_GENERATED_DIR", data_dir / "generated")
        ).resolve(),
        source_config_path=Path(
            os.getenv(
                "TENDERFUSION_SOURCE_CONFIG",
                BACKEND_DIR / "config" / "sources.local.json",
            )
        ).resolve(),
        enable_demo_sources=_as_bool(os.getenv("TENDERFUSION_ENABLE_DEMO_SOURCES"), default=True),
        scheduler_enabled=_as_bool(os.getenv("TENDERFUSION_SCHEDULER_ENABLED"), default=True),
    )


settings = load_settings()
