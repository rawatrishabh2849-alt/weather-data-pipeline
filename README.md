![tests](https://github.com/rawatrishabh2849-alt/weather-data-pipeline/actions/workflows/tests.yml/badge.svg)

# Weather Data Pipeline (India)

An ETL pipeline that pulls hourly weather data for five Indian cities from the
[Open-Meteo](https://open-meteo.com/) API, cleans it with pandas, loads it into a
SQLite database, and answers questions with SQL. Runs end-to-end with one command.

## Flow

Open-Meteo API → `extract/extract_weather.py` → raw JSON → `transform/clean_weather.py`
→ clean CSV + quality checks → `load/load_to_db.py` → SQLite (`cities`,
`weather_readings`) → `load/queries.sql` → answers

## Cities

Dehradun, Delhi, Mumbai, Bengaluru, Chennai.

## What it does

- **Extract** — calls the Open-Meteo forecast endpoint for 5 cities and saves raw JSON.
- **Transform** — flattens the hourly JSON into a table, renames columns, fixes types,
  and runs quality checks (no missing timestamps/temps, temps within −10 to 55 °C,
  no duplicate city+timestamp rows).
- **Load** — creates `cities` and `weather_readings` tables in `data/weather.db` and
  loads the clean data.
- **Query** — answers five questions in SQL.

## Schema

`cities`: city_id, name, latitude, longitude

`weather_readings`: reading_id, city_id → cities, timestamp (ISO, IST), temperature_c,
humidity_pct, precipitation_mm, wind_speed_kmh

## Example queries (`load/queries.sql`)

1. Hottest city each day
2. Average temperature per city
3. Rainy days per city
4. City with the highest average humidity
5. Daily temperature range (max − min) per city

## How to run

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python main.py
```

`main.py` runs extract → transform → load → query in order and logs each step to
`pipeline.log`. Individual steps can be run directly, for example:

```bash
python extract/extract_weather.py
python transform/clean_weather.py
python load/load_to_db.py
python load/run_queries.py
```

The pipeline is idempotent: `load_to_db.py` drops and recreates its tables on each run,
so running `main.py` repeatedly produces the same clean state rather than duplicates.

## Sample output

`python main.py` prints:

```
extract OK
transform OK
load OK
query OK
Pipeline complete — see pipeline.log
```

Averages across the 7-day sample loaded on 2 December 2026:

| City | Avg temp (°C) | Rainy days |
|------|---------------|------------|
| Mumbai | 27.27 | 0 |
| Chennai | 26.83 | 3 |
| Bengaluru | 22.85 | 1 |
| Delhi | 17.38 | 0 |
| Dehradun | 14.69 | 3 |

Mumbai was the hottest city on every day of the sample, which matches its coastal
location in early December.

## Project structure

```
weather-data-pipeline/
  extract/extract_weather.py   fetch raw JSON from the API
  transform/clean_weather.py   flatten, clean, validate
  load/load_to_db.py           create tables and load SQLite
  load/queries.sql             five analysis queries
  load/run_queries.py          runs queries.sql and prints results
  data/                        generated files (gitignored)
  main.py                      runs the whole pipeline
  requirements.txt
  README.md
```

## Notes and limitations

- Timestamps are stored as ISO strings in IST; SQLite has no native datetime type.
- Query 3 only returns cities that had rain, so zero-rain cities are absent rather
  than shown as 0.
- Query 1 returns multiple cities if they tie on the daily max.
- `run_queries.py` splits the SQL file on `;`, so queries containing `;` in a string
  literal would break.
- Uses SQLite for zero-setup; PostgreSQL is the obvious next step.
- Data is a 7-day forecast window, not a long historical archive.

## What I'd improve next

- Tests with pytest (schema, transform checks, query results)
- Scheduling (Task Scheduler/cron) and alerting on failure
- Airflow or a cloud store to replace the local runner
- Incremental loads and de-duplication across runs