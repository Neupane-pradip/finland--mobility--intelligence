# Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-04 | v1 = long-distance trains on HKI-TPE-TKU | Results can be checked by hand; fits Free Edition quota |
| 2026-12-04 | Bronze keeps all trains; filter in Silver | Scope can widen without re-fetching |
| 2026-12-04 | Fetch yesterday's date, not today | A finished day has final actual times |
| 2026-12-04 | Fetch data inside Databricks (Path A) | Internet test returned 200; Free Edition can reach rata.digitraffic.fi |
| 2026-12-04 | Raw files land in volume `workspace.fmi.raw` | Free Edition offers Unity Catalog volumes, not own cloud storage |
| 2026-12-04 | Laptop is for git, docs and local tests only; fetching runs in Databricks | Follows Path A; keeps one source of truth for fetched data |
| 2026-12-05 | Default run_date = yesterday in Europe/Helsinki, not UTC | Digitraffic dates trains by Finnish local date; cluster clock is UTC |
| 2026-12-05 | Removed empty scripts/fetch_trains.py | Fetching lives in notebooks/00_fetch.ipynb (Path A) |
| 2026-12-08 | Bronze = Delta table `workspace.fmi.bronze_trains`, overwrite per run_date with replaceWhere | Reruns replace a day instead of duplicating it (tested: 1760 rows before and after rerun) |
| 2026-12-08 | Bronze keeps timeTableRows nested | Raw shape stays as the API sent it; flattening is Silver's job |
| 2026-12-08 | Bronze writes use mergeSchema | API may add new fields on some days; table grows instead of failing |
| 2026-12-08 | No partitioning on Bronze | Table is small; Databricks advises against partitions under ~1 TB |
