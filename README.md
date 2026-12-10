# Finland Mobility Intelligence

Daily data pipeline on Databricks Free Edition for Finnish railway punctuality.

Digitraffic railway API -> Bronze -> Silver -> Quality -> Gold -> Dashboard

Scope (v1): long-distance trains stopping at 2+ of Helsinki (HKI), Tampere (TPE), Turku (TKU).

## Status
Steps 0-4 done (setup, fetch raw data, Bronze, Silver, data quality gate). Step 5 (Gold metrics) in progress: gold_train_legs done; route and station tables next. See [roadmap](docs/roadmap.md).

## Docs
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Decisions](docs/decisions.md)
- [Data dictionary](docs/data_dictionary.md)
