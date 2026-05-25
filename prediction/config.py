"""Centralised configuration loaded from environment / .env file.

All paths and tunables flow through this module so scripts behave identically
on the developer laptop, CI, and the production batch host.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass(frozen=True)
class Settings:
    data_root: Path
    polygon_api_key: str | None
    universe_file: Path
    cutoff_time: str
    timezone: str
    runs_dir: Path
    models_dir: Path

    @property
    def polygon_root(self) -> Path:
        return self.data_root / "polygon"

    @property
    def one_minute_root(self) -> Path:
        return self.polygon_root / "1m"

    @property
    def daily_root(self) -> Path:
        return self.polygon_root / "daily"


def load_settings() -> Settings:
    data_root = os.environ.get("TRENDMACHINE_DATA_ROOT", "./data")
    return Settings(
        data_root=Path(data_root).expanduser(),
        polygon_api_key=os.environ.get("POLYGON_API_KEY"),
        universe_file=Path(
            os.environ.get("TRENDMACHINE_UNIVERSE_FILE", "./config/universe_297.txt")
        ).expanduser(),
        cutoff_time=os.environ.get("TRENDMACHINE_CUTOFF_TIME", "10:00"),
        timezone=os.environ.get("TRENDMACHINE_TIMEZONE", "America/New_York"),
        runs_dir=Path(os.environ.get("TRENDMACHINE_RUNS_DIR", "./runs")).expanduser(),
        models_dir=Path(
            os.environ.get("TRENDMACHINE_MODELS_DIR", "./models/artifacts")
        ).expanduser(),
    )
