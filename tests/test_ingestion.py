from datetime import date, timedelta

import pytest
import requests

from ingestion import ingest_fx
from ingestion.download_data import EXPECTED_FILES
from ingestion.ingest_csv import main as ingest_csv_main
from ingestion.ingest_csv import table_name
from ingestion.ingest_fx import load_fx, parse_rates
from ingestion.utils import connect, row_count

# ---------- CSV ingestion ----------


def make_csvs(folder, rows=4):
    folder.mkdir(parents=True, exist_ok=True)
    for name in EXPECTED_FILES:
        header = (
            "order_id,order_purchase_timestamp"
            if name == "olist_orders_dataset.csv"
            else "id,value"
        )
        body = [f"o{i},2017-01-0{i + 1} 10:00:00" for i in range(rows)]
        (folder / name).write_text("\n".join([header, *body]) + "\n")


def test_table_names():
    assert table_name("olist_order_items_dataset.csv") == "order_items"
    assert (
        table_name("product_category_name_translation.csv") == "product_category_name_translation"
    )


def test_csv_ingestion_is_idempotent(tmp_path):
    csvs, wh = tmp_path / "csv", tmp_path / "wh.duckdb"
    make_csvs(csvs)
    args = ["--csv-folder", str(csvs), "--warehouse", str(wh)]
    assert ingest_csv_main(args) == 0
    assert ingest_csv_main(args) == 0  # second run must not duplicate rows

    con = connect(wh)
    for name in EXPECTED_FILES:
        assert row_count(con, f"raw.{table_name(name)}") == 4
    cols = [c[0] for c in con.execute("DESCRIBE raw.orders").fetchall()]
    assert cols[-2:] == ["_loaded_at", "_source_file"]


def test_csv_ingestion_fails_clearly_when_files_missing(tmp_path, capsys):
    assert (
        ingest_csv_main(["--csv-folder", str(tmp_path), "--warehouse", str(tmp_path / "w.db")]) == 1
    )
    assert "download_data.py" in capsys.readouterr().err


# ---------- FX ingestion (fake API, no internet) ----------


def fake_api(calls):
    def fetch(start, end):
        calls.append((start, end))
        days = [start + timedelta(d) for d in range((end - start).days + 1)]
        weekdays = [d for d in days if d.weekday() < 5]  # the real API skips weekends
        return {"rates": {d.isoformat(): {"USD": 0.3} for d in weekdays}}

    return fetch


def test_parse_rates_sorts_and_reads_usd():
    payload = {"rates": {"2016-09-02": {"USD": 0.31}, "2016-09-01": {"USD": 0.30}}}
    assert parse_rates(payload) == [(date(2016, 9, 1), 0.30), (date(2016, 9, 2), 0.31)]


def test_fx_load_is_incremental_and_idempotent(tmp_path):
    con, calls = connect(tmp_path / "wh.duckdb"), []
    fetch = fake_api(calls)

    first = load_fx(con, date(2017, 1, 2), date(2017, 1, 13), fetch)  # two work weeks
    assert first == 10
    assert load_fx(con, date(2017, 1, 2), date(2017, 1, 13), fetch) == 0  # nothing new
    assert len(calls) == 1  # second run did not call the API

    load_fx(con, date(2017, 1, 2), date(2017, 1, 20), fetch)  # one more week
    assert calls[-1][0] == date(2017, 1, 14)  # starts after the latest stored day
    assert row_count(con, "raw.fx_rates") == 15


def test_fetch_retries_then_succeeds(monkeypatch):
    attempts = []

    class Ok:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return {"rates": {}}

    def flaky_get(*args, **kwargs):
        attempts.append(1)
        if len(attempts) < 3:
            raise requests.ConnectionError("network down")
        return Ok()

    monkeypatch.setattr(ingest_fx.requests, "get", flaky_get)
    monkeypatch.setattr(ingest_fx.time, "sleep", lambda s: None)
    assert ingest_fx.fetch_rates(date(2017, 1, 2), date(2017, 1, 3)) == {"rates": {}}
    assert len(attempts) == 3


def test_fetch_gives_up_after_retries(monkeypatch):
    def always_down(*args, **kwargs):
        raise requests.ConnectionError("network down")

    monkeypatch.setattr(ingest_fx.requests, "get", always_down)
    monkeypatch.setattr(ingest_fx.time, "sleep", lambda s: None)
    with pytest.raises(requests.ConnectionError):
        ingest_fx.fetch_rates(date(2017, 1, 2), date(2017, 1, 3))
