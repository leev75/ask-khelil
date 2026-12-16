"""The daily pipeline, orchestrated with Prefect.

Run it once, now:
    uv run python orchestration/flows.py

Run it on a schedule (every day at 06:00) and keep it waiting for the next run:
    uv run python orchestration/flows.py --serve

With Docker, `docker compose up` does the second one (plus one run at start).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("PREFECT_SERVER_ANALYTICS_ENABLED", "false")

from prefect import flow, get_run_logger, task

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ingestion import download_data, ingest_csv, ingest_fx
from ingestion.utils import DEFAULT_WAREHOUSE

DBT_DIR = ROOT / "dbt" / "ask_khelil"
DEMO_DB = Path(os.getenv("DEMO_DB_PATH", "data/demo.duckdb"))
SCHEDULE = os.getenv("PIPELINE_CRON", "0 6 * * *")  # every day at 06:00


def _check(exit_code: int, step: str) -> None:
    if exit_code != 0:
        raise RuntimeError(f"{step} failed with exit code {exit_code}")


@task(retries=2, retry_delay_seconds=30)
def download() -> None:
    _check(download_data.main([]), "download")


@task
def load_csvs(warehouse: Path) -> None:
    _check(ingest_csv.main(["--warehouse", str(warehouse)]), "CSV ingestion")


@task(retries=3, retry_delay_seconds=60)
def load_fx(warehouse: Path) -> None:
    _check(ingest_fx.main(["--warehouse", str(warehouse)]), "FX ingestion")


@task
def dbt_build(warehouse: Path) -> None:
    """Build every model and run every test. Any failed test fails this task.

    dbt runs in its own process so it releases the warehouse file when it ends.
    """
    dbt = shutil.which("dbt") or str(Path(sys.executable).parent / "dbt")
    result = subprocess.run(
        [dbt, "build", "--project-dir", str(DBT_DIR), "--profiles-dir", str(DBT_DIR)],
        env={**os.environ, "DBT_DUCKDB_PATH": str(Path(warehouse).resolve())},
        capture_output=True,
        text=True,
        check=False,
    )
    print(result.stdout[-3000:])
    if result.returncode != 0:
        raise RuntimeError("dbt build failed: see the log above for the failing model or test")


@task
def export_demo_db(warehouse: Path, demo_db: Path) -> None:
    """Copy only the marts tables into a small file for the public demo app."""
    import duckdb

    logger = get_run_logger()
    demo_db.parent.mkdir(parents=True, exist_ok=True)
    tmp = demo_db.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    con = duckdb.connect(str(tmp))
    try:
        con.execute(f"ATTACH '{warehouse}' AS wh (READ_ONLY)")
        con.execute("CREATE SCHEMA marts")
        tables = [
            r[0]
            for r in con.execute(
                "SELECT table_name FROM duckdb_tables() "
                "WHERE database_name = 'wh' AND schema_name = 'marts' ORDER BY 1"
            ).fetchall()
        ]
        for t in tables:
            con.execute(f"CREATE TABLE marts.{t} AS SELECT * FROM wh.marts.{t}")
    finally:
        con.close()
    tmp.replace(demo_db)
    logger.info("Exported %d marts tables to %s", len(tables), demo_db)


@flow(name="daily_pipeline", log_prints=True)
def daily_pipeline(
    warehouse: Path = DEFAULT_WAREHOUSE, demo_db: Path = DEMO_DB, skip_download: bool = False
) -> None:
    """Download, load raw data, build and test the warehouse, export the demo DB."""
    if not skip_download:
        download()
    load_csvs(warehouse)
    load_fx(warehouse)
    dbt_build(warehouse)
    export_demo_db(warehouse, demo_db)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Ask Khelil pipeline.")
    parser.add_argument("--serve", action="store_true", help=f"run on schedule ({SCHEDULE})")
    parser.add_argument("--run-now", action="store_true", help="with --serve: also run once now")
    args = parser.parse_args()
    if args.serve:
        if args.run_now:
            daily_pipeline()
        daily_pipeline.serve(name="daily", cron=SCHEDULE)
    else:
        daily_pipeline()
