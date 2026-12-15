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
Steps 0-8 done (setup, fetch raw data, Bronze, Silver, data quality gate, Gold metrics, 15-day backfill with safe reruns, daily Databricks Job `fmi_daily` at 06:00 Helsinki, AI/BI dashboard). Next: Step 9 (tests + CI). See [roadmap](docs/roadmap.md).

## Dashboard
AI/BI dashboard `FMI Train Punctuality` ([source](FMI%20Train%20Punctuality.lvdash.json)), reading the Gold tables:
latest day loaded, on-time % and average arrival delay by route, on-time % per day per route, late departures % by station, worst 20 arrivals.
Bar charts and the table cover all loaded days; route and station % are computed from counts, never by averaging daily %.

## Results (28 Nov - 12 Dec 2026, 15 days)
- **Arrival at last triangle station:** 1,603 trains, 2.0 min late on average, 87.4% on time (under 5 min late), worst 73 min.
- **Most punctual route:** TKU-TPE 98.1% on time, then HKI-TKU 97.5%.
- **Least punctual routes:** HKI-TPE 80.5% and TPE-HKI 85.7% on time; worst delays 67 and 73 min.
- **Worst station for departures:** Tampere (TPE), 11.6% of departures 5+ min late; Helsinki (HKI) 4.3%, Turku (TKU) 3.2%.

## Docs
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Decisions](docs/decisions.md)
- [Data dictionary](docs/data_dictionary.md)
