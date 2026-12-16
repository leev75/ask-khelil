import duckdb

from orchestration.flows import export_demo_db


def test_export_demo_db_copies_only_marts(tmp_path):
    wh, demo = tmp_path / "wh.duckdb", tmp_path / "demo.duckdb"
    con = duckdb.connect(str(wh))
    con.execute("CREATE SCHEMA raw; CREATE SCHEMA marts")
    con.execute("CREATE TABLE raw.orders AS SELECT 1 AS x")
    con.execute("CREATE TABLE marts.fct_orders AS SELECT * FROM range(3) t(x)")
    con.close()

    export_demo_db.fn(wh, demo)

    out = duckdb.connect(str(demo), read_only=True)
    tables = out.execute("SELECT schema_name, table_name FROM duckdb_tables()").fetchall()
    assert tables == [("marts", "fct_orders")]
    assert out.execute("SELECT count(*) FROM marts.fct_orders").fetchone()[0] == 3
