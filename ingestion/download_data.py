"""Download the Olist Brazilian e-commerce dataset into data/raw/olist/.

The dataset is public on Kaggle (olistbr/brazilian-ecommerce). It is fetched with
`kagglehub`, which works for public datasets without an API key. If that fails,
download the zip by hand from Kaggle and run:

    uv run python ingestion/download_data.py --from-zip path/to/archive.zip
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
import zipfile
from pathlib import Path

KAGGLE_DATASET = "olistbr/brazilian-ecommerce"
DEFAULT_TARGET = Path("data/raw/olist")

EXPECTED_FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]


def missing_files(folder: Path) -> list[str]:
    """Return the expected CSV names that are not in `folder`."""
    return [name for name in EXPECTED_FILES if not (folder / name).is_file()]


def count_rows(csv_path: Path) -> int:
    """Count data rows, minus the header. Uses the csv module because some review
    comments contain line breaks, so counting lines would overcount."""
    with csv_path.open(newline="", encoding="utf-8") as f:
        return max(sum(1 for _ in csv.reader(f)) - 1, 0)


def copy_csvs(source: Path, target: Path) -> None:
    """Copy the expected CSVs from `source` (searched recursively) into `target`."""
    target.mkdir(parents=True, exist_ok=True)
    for name in EXPECTED_FILES:
        matches = list(source.rglob(name))
        if matches:
            shutil.copy2(matches[0], target / name)


def extract_zip(zip_path: Path, target: Path) -> None:
    """Extract only the expected CSVs from a downloaded Kaggle zip."""
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.namelist():
            name = Path(member).name
            if name in EXPECTED_FILES:
                (target / name).write_bytes(zf.read(member))


def download_with_kagglehub() -> Path:
    import kagglehub  # imported here so the rest of the module works without it

    return Path(kagglehub.dataset_download(KAGGLE_DATASET))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    parser.add_argument("--from-zip", type=Path, help="use a zip you downloaded by hand")
    parser.add_argument("--force", action="store_true", help="download again even if present")
    args = parser.parse_args(argv)

    if not args.force and not missing_files(args.target):
        print(f"All {len(EXPECTED_FILES)} files already in {args.target}, nothing to do.")
    elif args.from_zip:
        extract_zip(args.from_zip, args.target)
    else:
        print(f"Downloading {KAGGLE_DATASET} from Kaggle...")
        copy_csvs(download_with_kagglehub(), args.target)

    missing = missing_files(args.target)
    if missing:
        print(f"Missing files in {args.target}: {', '.join(missing)}", file=sys.stderr)
        return 1

    print(f"\n{'file':<42}{'rows':>10}")
    for name in EXPECTED_FILES:
        print(f"{name:<42}{count_rows(args.target / name):>10,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
