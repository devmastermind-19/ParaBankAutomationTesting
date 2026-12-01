"""
config.py - Centralized Environment Configuration
=================================================
Loads runtime configuration from `.env` (if present) and OS environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)


def _as_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Centralized framework settings for local and CI execution."""

    BASE_URL = os.getenv("BASE_URL", "https://parabank.parasoft.com/parabank").rstrip("/")
    BROWSER = os.getenv("BROWSER", "chromium").strip().lower()
    HEADLESS = _as_bool(os.getenv("HEADLESS"), default=False)
    SLOW_MO = int(os.getenv("SLOW_MO", "200"))
    ENVIRONMENT = os.getenv("PARABANK_ENV", "QA")

    # Excel configuration
    EXCEL_FILE_PATH = os.getenv(
        "EXCEL_FILE_PATH",
        str(PROJECT_ROOT / "data" / "test_data.xlsx"),
    )

    # MySQL configuration (XAMPP locally / MySQL service in CI)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_NAME = os.getenv("DB_NAME", "parabank_automation_db")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    # Redis configuration (WSL locally / Redis service in CI)
    REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "") or None

    # Reporting & Screenshots
    ALLURE_RESULTS_DIR = os.getenv("ALLURE_RESULTS_DIR", str(PROJECT_ROOT / "allure-results"))
    SCREENSHOTS_DIR = os.getenv("SCREENSHOTS_DIR", str(PROJECT_ROOT / "screenshots"))
