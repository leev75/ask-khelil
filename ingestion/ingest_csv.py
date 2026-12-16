"""Load the 9 Olist CSV files into the `raw` schema of the warehouse.

Each file becomes one table, copied as it is (every column kept as text), plus two
audit columns: `_loaded_at` and `_source_file`. Every run replaces the tables
completely (full refresh), so running it twice gives the same result.

    uv run python ingestion/ingest_csv.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):  # allow `python ingestion/ingest_csv.py`
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ingestion.download_data import DEFAULT_TARGET as CSV_FOLDER
from ingestion.download_data import EXPECTED_FILES, missing_files
from ingestion.utils import DEFAULT_WAREHOUSE, RAW_SCHEMA, connect, row_count


def table_name(csv_name: str) -> str:
    """olist_order_items_dataset.csv -> order_items."""
    name = csv_name.removesuffix(".csv").removeprefix("olist_").removesuffix("_dataset")
    return name


def load_csv(con, csv_path: Path) -> tuple[str, int]:
    """Replace raw.<table> with the contents of `csv_path`. Returns (table, rows)."""
    table = f"{RAW_SCHEMA}.{table_name(csv_path.name)}"
    # all_varchar keeps values exactly as written; types are fixed in dbt staging.
    con.execute(
        f"""
        CREATE OR REPLACE TABLE {table} AS
        SELECT
            *,
            current_timestamp AS _loaded_at,
            ? AS _source_file
        FROM read_csv(?, header = true, all_varchar = true)
        """,
        [csv_path.name, str(csv_path)],
    )
    return table, row_count(con, table)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load Olist CSVs into raw.")
    parser.add_argument("--csv-folder", type=Path, default=CSV_FOLDER)
    parser.add_argument("--warehouse", type=Path, default=DEFAULT_WAREHOUSE)
    args = parser.parse_args(argv)

    missing = missing_files(args.csv_folder)
    if missing:
        print(
            f"Missing {len(missing)} file(s) in {args.csv_folder}. "
            "Run `uv run python ingestion/download_data.py` first.",
            file=sys.stderr,
        )
        return 1

    con = connect(args.warehouse)
    try:
        print(f"{'table':<36}{'rows':>12}")
        for name in EXPECTED_FILES:
            table, rows = load_csv(con, args.csv_folder / name)
            print(f"{table:<36}{rows:>12,}")
    finally:
        con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
