.PHONY: setup ingest dbt docs pipeline app test eval lint

DBT_DIRS = --project-dir dbt/ask_khelil --profiles-dir dbt/ask_khelil

setup:      ## install dependencies and download the Olist data
	uv sync
	uv run python ingestion/download_data.py

ingest:     ## load the CSVs and exchange rates into data/warehouse.duckdb (raw schema)
	uv run python ingestion/ingest_csv.py
	uv run python ingestion/ingest_fx.py

dbt:        ## build all dbt models and run every data test
	uv run dbt build $(DBT_DIRS)

docs:       ## open the dbt docs website with the lineage graph
	uv run dbt docs generate $(DBT_DIRS)
	uv run dbt docs serve $(DBT_DIRS)

pipeline:   ## run the whole Prefect flow once: download, ingest, dbt build, export demo DB
	uv run python orchestration/flows.py

app:        ## start the chat app on http://localhost:8501
	uv run streamlit run app/streamlit_app.py

test:
	uv run pytest

eval:
	uv run python evals/run_evals.py

lint:
	uv run ruff check . && uv run ruff format --check .
