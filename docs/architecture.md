# Architecture

## Flow
```mermaid
flowchart LR
    A[Digitraffic API] --> B[Fetch yesterday<br/>Databricks task]
    B --> C[Volume<br/>raw JSON Lines]
    C --> D[Bronze]
    D --> E[Silver]
    E --> F{Quality gate}
    F -->|pass| G[Gold]
    F -->|fail| X[Stop + email]
    G --> H[Dashboard]
```

## Tables
| Layer | Table | One row = | Write mode |
|---|---|---|---|
| Bronze | bronze_trains | one train per day (raw) | replaceWhere |
| Silver | silver_stop_events | one stop of one train | MERGE |
| Quality | dq_results | one check per run | append |
| Gold | gold_train_legs | one train's trip per day | replaceWhere |
| Gold | gold_route_daily | one route per day | replaceWhere |
| Gold | gold_station_daily | one station per day | replaceWhere |

## Scope
Long-distance trains stopping at 2+ of Helsinki (HKI), Tampere (TPE), Turku (TKU).
Bronze keeps all trains; filtering happens in Silver.
