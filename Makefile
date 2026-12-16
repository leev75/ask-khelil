.PHONY: setup pipeline app test eval lint

setup:      ## install dependencies and download the Olist data
	uv sync
	uv run python ingestion/download_data.py

pipeline:   ## ingest, then build and test the dbt models
	uv run python orchestration/flows.py

app:        ## start the chat app on http://localhost:8501
	uv run streamlit run app/streamlit_app.py

test:
	uv run pytest

eval:
	uv run python evals/run_evals.py

lint:
	uv run ruff check . && uv run ruff format --check .
