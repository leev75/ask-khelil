# Ask Khelil

**An AI data analyst for an online marketplace.** Ask a business question in plain English, and the agent writes SQL, runs it on a clean, tested warehouse, draws a chart and explains the answer, always showing the SQL it used.

> Status: in progress (Phase 0 of 8). Demo link, results and diagrams will be added as each phase ships.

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

```bash
cp .env.example .env   # add your free API keys
make setup             # install and download the data
make pipeline          # build the warehouse
make app               # open http://localhost:8501
```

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
