# Voiceover script and captions

The videos in this folder use this voiceover in my own cloned voice, made by `voiceover.py --engine clone` from a 20-second recording. To record your own voice instead, read these lines at a calm pace; each one fits its time slot. They also work as captions on LinkedIn.

| Time | Line |
| --- | --- |
| 0:00 | This is Ask Khelil: an AI data analyst, built on a real data pipeline. |
| 0:06 | First, ingestion. Nine Olist CSV files and daily exchange rates load into DuckDB. That's ninety-nine thousand orders. |
| 0:17 | Next, dbt cleans and models the data, layer by layer. |
| 0:23 | The result is a star schema, with eighty-four builds and tests passing. |
| 0:29 | One finding: late orders average 2.3 stars. On-time orders get 4.3. |
| 0:35 | Prefect runs the whole pipeline every day: download, load, build, test, and export. Flaky steps retry on their own, every run is logged, and Docker starts it all with one command. |
| 0:49 | Next comes the agent. Ask a question in plain English, and it writes the SQL, runs it, and explains the answer. |
| 0:57 | The code is on GitHub. Thanks for watching. |

## LinkedIn post idea

> I'm building Ask Khelil, an AI data analyst, in public. Before any AI, it needs clean, tested data, so the first three phases are the pipeline: Python ingestion into DuckDB, a dbt star schema with 84 passing builds and tests, and a daily Prefect flow in Docker. One early finding: late deliveries cut review scores from 4.29 to 2.27 stars. Next up: the agent that turns questions into SQL. Code: github.com/leev75/ask-khelil
