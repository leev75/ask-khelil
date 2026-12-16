# Ask Khelil

![Ask Khelil pipeline: sources, DuckDB, dbt, marts, AI agent](docs/animation/pipeline.gif)

**An AI data analyst for an online marketplace.** Ask a business question in plain English, and the agent writes SQL, runs it on a clean, tested warehouse, draws a chart and explains the answer, always showing the SQL it used.

> Status: in progress. Phases 0 to 3 done: data loaded, modelled and tested with dbt, orchestrated with Prefect and running in Docker. Demo link, results and diagrams will be added as each phase ships. Watch the [one-minute pipeline video](docs/animation/ask_khelil_pipeline.mp4) ([how it's made](docs/animation/)).

## The business problem

Marketplace teams wait days for an analyst to answer routine questions such as *"Which states had the most late deliveries last quarter?"*. Ask Khelil answers them in seconds, and its accuracy is measured on a fixed set of test questions.

## How it works

1. **Ingestion (Python):** the [Olist Brazilian e-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (about 100k orders, 9 CSV files) and daily BRL to USD rates from the free [Frankfurter API](https://frankfurter.dev/).
2. **Warehouse (DuckDB + dbt):** raw, staging, intermediate and marts layers, a star schema, and data tests.
3. **Orchestration (Prefect) and Docker:** one daily flow; `docker compose up` runs everything.
4. **Agent:** an LLM tool loop with SQL safety guardrails, memory and self-correction.
5. **Evaluation:** execution accuracy on 80 hand-checked questions.
6. **App:** a Streamlit chat with charts.

The whole stack is free: open-source tools and free LLM tiers (Groq, Google Gemini) or a local model with Ollama.

## Run it yourself

You need [Git](https://git-scm.com/downloads), [uv](https://docs.astral.sh/uv/getting-started/installation/) (installs Python and all packages) and, from Phase 3 on, [Docker Desktop](https://www.docker.com/products/docker-desktop/). All free.

```bash
git clone https://github.com/leev75/ask-khelil.git
cd ask-khelil
uv sync                                     # install Python packages
uv run python ingestion/download_data.py    # download the Olist data (about 43 MB)
uv run python ingestion/ingest_csv.py       # load the 9 CSVs into data/warehouse.duckdb
uv run python ingestion/ingest_fx.py        # load daily BRL to USD rates
uv run dbt build --project-dir dbt/ask_khelil --profiles-dir dbt/ask_khelil   # clean, model and test
uv run pytest                               # run the tests
```

### Or run everything with Docker

With [Docker Desktop](https://www.docker.com/products/docker-desktop/) running:

```bash
docker compose up --build
```

This starts the Prefect dashboard at http://localhost:4200 and a worker that runs the whole pipeline once (download, load, `dbt build`, export the demo database), then again every day at 06:00 UTC. The warehouse files appear in your `data/` folder. Stop it with `Ctrl+C`, then `docker compose down`.

Without Docker, `uv run python orchestration/flows.py` runs the same pipeline once.

Copy `.env.example` to `.env` and add your free API keys when you reach the agent phase. On macOS or Linux, `make setup`, `make test` and the other `make` targets do the same steps.

## The warehouse

dbt builds three layers on top of the raw data:

| Layer | What it does | Models |
| --- | --- | --- |
| `staging` (views) | clean names, real types, English categories, no duplicates | one `stg_` model per source |
| `intermediate` (views) | business rules: revenue in USD, delivery lateness, repeat customers, daily FX with weekends filled | `int_fx_daily`, `int_order_revenue`, `int_order_delivery`, `int_customer_orders`, `int_order_reviews` |
| `marts` (tables) | star schema the agent reads | `fct_orders`, `fct_order_items`, `dim_customers`, `dim_sellers`, `dim_products`, `dim_date` |

Every mart column is documented, and 64 data tests (unique keys, valid relationships, accepted values, no negative revenue, every order day has an exchange rate, order and line totals agree) run on every build. A first finding: delivered orders that arrive late average **2.27 stars**, against **4.29** for on-time orders.

## Repo layout

| Folder | What is in it |
| --- | --- |
| `ingestion/` | scripts that load CSVs and the FX API into the `raw` schema |
| `dbt/` | dbt models and tests |
| `orchestration/` | the Prefect flow |
| `semantic/` | the business glossary the agent reads |
| `agent/` | the tool loop, tools, guardrails, memory and prompts |
| `app/` | the Streamlit chat app |
| `evals/` | the golden question set, the eval runner and reports |
| `tests/` | unit tests |
