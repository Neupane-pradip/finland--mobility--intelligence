# Finland Mobility Intelligence

Daily data pipeline on Databricks Free Edition for Finnish railway punctuality.

Digitraffic railway API -> Bronze -> Silver -> Quality -> Gold -> Dashboard

Scope (v1): long-distance trains stopping at 2+ of Helsinki (HKI), Tampere (TPE), Turku (TKU).

## Status
Steps 0-5 done (setup, fetch raw data, Bronze, Silver, data quality gate, Gold metrics). Step 6 (safe reruns + 7 days of data) in progress. See [roadmap](docs/roadmap.md).

## First results (10 Dec 2026, one day)
- **Most punctual routes:** HKI-TKU, TKU-TPE and TPE-TKU, all 100% on time (under 5 min late).
- **Least punctual routes:** HKI-TPE 68.8% and TPE-HKI 76.5% on time; worst delays 34 and 44 min.
- **Worst station for departures:** Tampere (TPE), 20% of departures 5+ min late; Turku (TKU) had none.

One day only; Step 6 loads 7 days for steadier numbers.

## Docs
- [Architecture](docs/architecture.md)
- [Roadmap](docs/roadmap.md)
- [Decisions](docs/decisions.md)
- [Data dictionary](docs/data_dictionary.md)
