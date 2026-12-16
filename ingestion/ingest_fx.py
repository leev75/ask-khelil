"""Load daily BRL to USD exchange rates from the free Frankfurter API into raw.fx_rates.

The load is incremental: it only asks the API for days after the latest date
already stored. Rows are keyed by date, so a re-run never creates duplicates.
Weekends and holidays have no rate in the API; that gap is kept here and filled
later in dbt.

    uv run python ingestion/ingest_fx.py
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

import duckdb
import requests

if __package__ in (None, ""):  # allow `python ingestion/ingest_fx.py`
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ingestion.utils import DEFAULT_WAREHOUSE, RAW_SCHEMA, connect, row_count

API_URL = "https://api.frankfurter.dev/v1/{start}..{end}"
BASE, QUOTE = "BRL", "USD"
TABLE = f"{RAW_SCHEMA}.fx_rates"
# Fallback range = the Olist order period, used if raw.orders is not loaded yet.
DEFAULT_START, DEFAULT_END = date(2016, 9, 1), date(2018, 10, 31)

Fetcher = Callable[[date, date], dict]


def fetch_rates(start: date, end: date, retries: int = 3, backoff: float = 2.0) -> dict:
    """Call the API for one date range. Retries on network errors and 5xx/429."""
    url = API_URL.format(start=start.isoformat(), end=end.isoformat())
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, params={"base": BASE, "symbols": QUOTE}, timeout=30)
            if resp.status_code == 429 or resp.status_code >= 500:
                raise requests.HTTPError(f"HTTP {resp.status_code}", response=resp)
            resp.raise_for_status()
            return resp.json()
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as err:
            retryable = not isinstance(err, requests.HTTPError) or (
                err.response is not None
                and (err.response.status_code == 429 or err.response.status_code >= 500)
            )
            if attempt == retries or not retryable:
                raise
            wait = backoff**attempt
            print(f"API call failed ({err}); retry {attempt}/{retries - 1} in {wait:.0f}s")
            time.sleep(wait)
    raise RuntimeError("unreachable")


def parse_rates(payload: dict) -> list[tuple[date, float]]:
    """{'rates': {'2016-09-01': {'USD': 0.309}, ...}} -> [(date, rate), ...]."""
    return sorted(
        (date.fromisoformat(day), float(values[QUOTE]))
        for day, values in payload.get("rates", {}).items()
        if QUOTE in values
    )


def ensure_table(con) -> None:
    con.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {TABLE} (
            rate_date DATE PRIMARY KEY,
            base_currency VARCHAR,
            quote_currency VARCHAR,
            rate DOUBLE,
            _loaded_at TIMESTAMP
        )
        """
    )


def order_date_range(con) -> tuple[date, date]:
    """Use the purchase dates in raw.orders when loaded, else the default range."""
    try:
        lo, hi = con.execute(
            f"SELECT min(order_purchase_timestamp)::DATE, max(order_purchase_timestamp)::DATE "
            f"FROM {RAW_SCHEMA}.orders"
        ).fetchone()
        if lo and hi:
            return lo, hi
    except duckdb.CatalogException:
        print("raw.orders not loaded yet; using the default Olist date range")
    return DEFAULT_START, DEFAULT_END


def next_start(con, start: date) -> date:
    """First day to fetch: the day after the latest stored rate, or `start`."""
    latest = con.execute(f"SELECT max(rate_date) FROM {TABLE}").fetchone()[0]
    return max(start, latest + timedelta(days=1)) if latest else start


def load_fx(con, start: date, end: date, fetch: Fetcher = fetch_rates) -> int:
    """Fetch missing days in [start, end] and upsert them. Returns rows written."""
    ensure_table(con)
    first = next_start(con, start)
    if first > end:
        return 0
    rows = parse_rates(fetch(first, end))
    if rows:
        con.executemany(
            f"INSERT OR REPLACE INTO {TABLE} VALUES (?, ?, ?, ?, current_timestamp)",
            [(d, BASE, QUOTE, r) for d, r in rows],
        )
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load BRL to USD rates into raw.fx_rates.")
    parser.add_argument("--warehouse", type=Path, default=DEFAULT_WAREHOUSE)
    parser.add_argument("--start", type=date.fromisoformat, help="default: first order date")
    parser.add_argument("--end", type=date.fromisoformat, help="default: last order date")
    args = parser.parse_args(argv)

    con = connect(args.warehouse)
    try:
        lo, hi = order_date_range(con)
        start, end = args.start or lo, args.end or hi
        written = load_fx(con, start, end)
        print(
            f"{TABLE}: {written:,} new rows for {start} to {end}, "
            f"{row_count(con, TABLE):,} rows in total"
        )
    finally:
        con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
