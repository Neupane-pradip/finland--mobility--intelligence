# Finland Mobility Intelligence

Daily data pipeline on Databricks Free Edition for Finnish railway punctuality.

Digitraffic railway API -> Bronze -> Silver -> Quality -> Gold -> Dashboard

Scope (v1): long-distance trains stopping at 2+ of Helsinki (HKI), Tampere (TPE), Turku (TKU).

## Notebooks
Run in order, each for one `run_date` (empty widget = yesterday, Helsinki time).

| Notebook | Does |
|---|---|
| `00_setup` | Creates schema `workspace.fmi` and the raw volume (once) |
| `00_fetch` | Saves one day of trains from the API to the volume |
| `01_bronze` | Loads the raw file into `bronze_trains` |
| `02_silver` | One row per stop event into `silver_stop_events` (MERGE) |
| `03_quality` | 5 checks on Silver, logged to `dq_results`; stops on failure |
| `04_gold` | Builds `gold_train_legs`, `gold_route_daily`, `gold_station_daily` |
| `05_backfill` | Runs `00_fetch`..`04_gold` for a range of days (default 15 ending yesterday), checks a rerun keeps row counts, answers Q1-Q3 for the range |

## Status
Steps 0-9 done (setup, fetch raw data, Bronze, Silver, data quality gate, Gold metrics, 15-day backfill with safe reruns, daily Databricks Job `fmi_daily` at 06:00 Helsinki, AI/BI dashboard, tests + CI). Next: Step 10, README + portfolio. See [roadmap](docs/roadmap.md).

## Tests
Shared logic lives in `src/fmi/` and the notebooks import it, so the daily Job runs the same code the tests check.

| Module | Tested rules |
|---|---|
| `dates.py` | empty widget = yesterday, spaces ignored, invalid dates fail |
| `gold.py` | 5-min on-time rule, no actual arrival = no delay, on-time % and late % only count trains that really arrived or left |

The Gold tests run a local Spark on a few hand-made rows. GitHub Actions runs `pytest` on every push and pull request (Python 3.13, Java 17).

Run locally (needs Java 17+):
```
pip install -r requirements.txt
pytest
```

## Dashboard
AI/BI dashboard `FMI Train Punctuality` ([source](FMI%20Train%20Punctuality.lvdash.json)), reading the Gold tables:
latest day loaded, on-time % and average arrival delay by route, on-time % per day per route, late departures % by station, worst 20 arrivals.
Bar charts and the table cover all loaded days; route and station % are computed from counts, never by averaging daily %.

## Results (28 Nov - 17 Dec 2026, 20 days)
- **Arrival at last triangle station:** 2,153 trains, 2.5 min late on average, 84.4% on time (under 5 min late), worst 146 min.
- **Most punctual route:** HKI-TKU 97.0% on time, then TKU-TPE 93.9%.
- **Least punctual routes:** HKI-TPE 76.8% and TPE-HKI 80.4% on time; worst delays 146 and 73 min.
- **Worst station for departures:** Tampere (TPE), 15.1% of departures 5+ min late; Helsinki (HKI) 5.5%, Turku (TKU) 3.5%.

## Docs
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Decisions](docs/decisions.md)
- [Data dictionary](docs/data_dictionary.md)
