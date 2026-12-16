# Voiceover script and captions

Optional. The video works without sound: every point is on screen. Use this if you want to record a voiceover (any phone mic is fine) or paste captions on LinkedIn. Read at a calm pace; each block fits its time slot.

| Time | Say or caption |
| --- | --- |
| 0:00 to 0:06 | This is Ask Khelil: an AI data analyst, built on top of a real data pipeline. |
| 0:06 to 0:17 | First, ingestion. Nine CSV files from Olist, a Brazilian marketplace, plus daily exchange rates from the Frankfurter API, load into DuckDB. That's ninety-nine thousand orders. Reloading is safe to repeat, and exchange rates only fetch new days. |
| 0:17 to 0:23 | Next, dbt cleans and models the data in layers: staging, intermediate, and marts. |
| 0:23 to 0:29 | The result is a star schema, two fact tables and four dimensions, with eighty-four builds and tests passing. |
| 0:29 to 0:35 | And the data already tells a story: late deliveries average 2.3 stars, against 4.3 for on-time orders. |
| 0:35 to 0:49 | Prefect runs the whole pipeline every day: download, load, build, test, export. Flaky steps retry on their own, every run is logged, and Docker starts it all with one command. |
| 0:49 to 0:57 | Next comes the agent: ask a question in plain English, and it writes the SQL, runs it, and explains the answer. |
| 0:57 to 1:01 | The code is on GitHub at leev75 slash ask-khelil. |

## LinkedIn post idea

> I'm building Ask Khelil, an AI data analyst, in public. Before any AI, it needs clean, tested data, so the first three phases are the pipeline: Python ingestion into DuckDB, a dbt star schema with 84 passing builds and tests, and a daily Prefect flow in Docker. One early finding: late deliveries cut review scores from 4.29 to 2.27 stars. Next up: the agent that turns questions into SQL. Code: github.com/leev75/ask-khelil
