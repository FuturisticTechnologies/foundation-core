"""The test suite must not need a database server unless one is configured."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
_PRINT_URLS = (
    "import os, tests.conftest; "
    "print(os.environ['DATABASE_URL']); print(os.environ['DATABASE_URL_SYNC'])"
)


def _database_urls_after_conftest(**overrides: str) -> list[str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"DATABASE_URL", "DATABASE_URL_SYNC"}
    }
    env.update(overrides)
    result = subprocess.run(
        [sys.executable, "-c", _PRINT_URLS],
        cwd=_BACKEND,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.split()


def test_defaults_to_a_temporary_sqlite_database() -> None:
    async_url, sync_url = _database_urls_after_conftest()
    assert async_url.startswith("sqlite+aiosqlite:///")
    assert sync_url.startswith("sqlite:///")
    assert async_url.removeprefix("sqlite+aiosqlite:///") == sync_url.removeprefix("sqlite:///")


def test_keeps_the_database_urls_ci_sets() -> None:
    async_url = "postgresql+asyncpg://payroll:payroll_dev_pwd@localhost:5432/payroll"
    sync_url = "postgresql+psycopg2://payroll:payroll_dev_pwd@localhost:5432/payroll"
    assert _database_urls_after_conftest(
        DATABASE_URL=async_url, DATABASE_URL_SYNC=sync_url
    ) == [async_url, sync_url]
