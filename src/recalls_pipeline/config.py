"""Settings loaded from environment variables (and a local .env file)."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    base_url: str
    page_size: int
    request_timeout: int
    max_retries: int
    log_level: str
    duckdb_path: str


def get_settings() -> Settings:
    return Settings(
        api_key=os.getenv("OPENFDA_API_KEY") or None,
        base_url=os.getenv("OPENFDA_BASE_URL", "https://api.fda.gov/device/enforcement.json"),
        page_size=int(os.getenv("PAGE_SIZE", "100")),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30")),
        max_retries=int(os.getenv("MAX_RETRIES", "5")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        duckdb_path=os.getenv("DUCKDB_PATH", "data/recalls.duckdb"),
    )
