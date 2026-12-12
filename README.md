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

## Status
Steps 0-5 done (setup, fetch raw data, Bronze, Silver, data quality gate, Gold metrics). Step 6 (safe reruns + 7 days of data) in progress. See [roadmap](docs/roadmap.md).

## Docs
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Decisions](docs/decisions.md)
- [Data dictionary](docs/data_dictionary.md)
