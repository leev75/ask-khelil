"""Shared helpers for the ingestion scripts."""

from __future__ import annotations

import os
from pathlib import Path

import duckdb
from dotenv import load_dotenv

load_dotenv()

DEFAULT_WAREHOUSE = Path(os.getenv("WAREHOUSE_PATH", "data/warehouse.duckdb"))
RAW_SCHEMA = "raw"


def connect(path: Path | str = DEFAULT_WAREHOUSE) -> duckdb.DuckDBPyConnection:
    """Open the warehouse file (created if missing) and make sure `raw` exists."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(path))
    con.execute(f"CREATE SCHEMA IF NOT EXISTS {RAW_SCHEMA}")
    return con


def row_count(con: duckdb.DuckDBPyConnection, table: str) -> int:
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
