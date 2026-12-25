# Data Dictionary

## Raw file: `/Volumes/workspace/fmi/raw/trains/date=YYYY-MM-DD/trains.jsonl`
Source: `GET https://rata.digitraffic.fi/api/v1/trains/{date}`. One line = one train on one departure date.

### Train fields
| Field | Type | Meaning |
|---|---|---|
| trainNumber | int | Train number; unique per departureDate |
| departureDate | date string | Departure date of the train, Finnish local date |
| operatorShortCode | string | Operator, e.g. `vr` |
| trainType | string | e.g. `IC`, `S`, `PYO`, `HL` |
| trainCategory | string | e.g. `Long-distance`, `Commuter`, `Cargo` |
| commuterLineID | string | Commuter line letter; empty for long-distance |
| runningCurrently | bool | Train is running right now |
| cancelled | bool | Whole train cancelled |
| version | long | Change version of the record |
| timetableType | string | `REGULAR` or `ADHOC` |
| timeTableRows | array | One entry per arrival/departure at a station (below) |

### timeTableRows fields
| Field | Type | Meaning |
|---|---|---|
| stationShortCode | string | Station code, e.g. `HKI`, `TPE`, `TKU` |
| type | string | `ARRIVAL` or `DEPARTURE` |
| trainStopping | bool | Train stops at the station |
| commercialStop | bool | Passengers can board/alight |
| cancelled | bool | This stop cancelled |
| scheduledTime | timestamp string (UTC) | Planned time |
| actualTime | timestamp string (UTC) | Real time; missing if not yet happened |
| differenceInMinutes | int | actual - scheduled, in minutes (positive = late) |
| causes | array | Delay cause codes |

Times from the API are UTC (`...Z`). Store as UTC; convert to Europe/Helsinki only for display.

## Tables
### bronze_trains (`workspace.fmi.bronze_trains`)
One row = one train on one run_date, as read from the raw file. Written by `notebooks/01_bronze.ipynb`.

| Column | Type | Meaning |
|---|---|---|
| all raw train fields | as above | Same fields as the raw file; `timeTableRows` stays a nested array |
| run_date | date | Date folder the row was loaded from; used by replaceWhere |
| ingested_at | timestamp (UTC) | When the row was written to Bronze |
| source_file | string | Path of the raw file the row came from |

### silver_stop_events (`workspace.fmi.silver_stop_events`)
One row = one arrival or departure of one train at one station. Written by `notebooks/02_silver.ipynb`.
Only long-distance trains that stop at 2+ of HKI, TPE, TKU. Key: departure_date, train_number, station, event_type, scheduled_at.

| Column | Type | Meaning |
|---|---|---|
| departure_date | date | Day the train left its first station (Finnish local date), which can be outside HKI, TPE and TKU; night trains can reach these stations the next day |
| train_number | long | Train number; unique per departure_date |
| train_type | string | e.g. `IC`, `S` |
| train_cancelled | boolean | Whole train cancelled |
| station | string | Station code, e.g. `HKI` |
| event_type | string | `ARRIVAL` or `DEPARTURE` |
| scheduled_at | timestamp (UTC) | Planned time |
| actual_at | timestamp (UTC) | Real time; null if it did not happen |
| delay_min | long | Delay in whole minutes from the API (rounded) |
| train_stopping | boolean | false = train only passes the station |
| commercial_stop | boolean | Passengers can board/alight |
| stop_cancelled | boolean | This stop cancelled |

### dq_results (`workspace.fmi.dq_results`)
One row = one check in one run. Written by `notebooks/03_quality.ipynb`. Append-only.

| Column | Type | Meaning |
|---|---|---|
| run_date | date | Day that was checked |
| check_name | string | rows_exist, key_unique, key_not_null, event_type_valid, delay_reasonable |
| failed_rows | long | Rows breaking the rule; 0 = pass |
| passed | boolean | failed_rows == 0 |
| checked_at | timestamp (UTC) | When the check ran |

### gold_train_legs (`workspace.fmi.gold_train_legs`)
One row = one train's leg on one day: the part of its trip between scope stations (first scope departure to last scope arrival). Written by `notebooks/04_gold.ipynb`.
Key: departure_date, train_number. Only real stops (train_stopping) at HKI, TPE, TKU count.

| Column | Type | Meaning |
|---|---|---|
| departure_date | date | Day the train left its first station (Finnish local date), which can be outside HKI, TPE and TKU; night trains can reach these stations the next day |
| train_number | long | Train number; unique per departure_date |
| train_type | string | e.g. `IC`, `S` |
| train_cancelled | boolean | Whole train cancelled |
| route | string | `from_station-to_station`, e.g. `HKI-TPE` (HKI = Helsinki, TPE = Tampere, TKU = Turku) |
| from_station | string | First scope station the train departs from |
| to_station | string | Last scope station the train arrives at |
| departed_at | timestamp (UTC) | Planned departure from from_station, not the actual time |
| arrived_at | timestamp (UTC) | Planned arrival at to_station, not the actual time; actual is about arrived_at + arrival_delay_min |
| arrival_delay_min | long | Delay at to_station; null if the train never arrived there |
| on_time | boolean | arrival_delay_min < 5; null when the train was cancelled or never arrived, so count it in trains but not in on-time % |

### gold_route_daily (`workspace.fmi.gold_route_daily`)
One row = one route on one day. Built from gold_train_legs in `notebooks/04_gold.ipynb`.
Key: departure_date, route. Routes are directional: `HKI-TPE` and `TPE-HKI` are separate rows.

| Column | Type | Meaning |
|---|---|---|
| departure_date | date | Day the train left its first station (Finnish local date), which can be outside HKI, TPE and TKU; night trains can reach these stations the next day |
| route | string | `from_station-to_station`, e.g. `HKI-TPE` (HKI = Helsinki, TPE = Tampere, TKU = Turku) |
| trains | long | Legs on this route |
| cancelled | long | Legs whose whole train was cancelled |
| arrived | long | Legs with a real arrival (arrival_delay_min not null) |
| on_time_trains | long | Legs under 5 min late at arrival |
| avg_delay_min | double | Average arrival delay of arrived legs, 1 decimal |
| max_delay_min | long | Largest arrival delay |
| on_time_pct | double | 100 * on_time_trains / arrived, 1 decimal; null if arrived = 0 |

Across days, compute % from the counts (sum(on_time_trains) / sum(arrived)), never by averaging on_time_pct.

### gold_station_daily (`workspace.fmi.gold_station_daily`)
One row = one scope station on one day. Built from Silver departures (real stops at HKI, TPE, TKU) in `notebooks/04_gold.ipynb`.
Key: departure_date, station. Counts every departure from the station, including trains passing through to stations outside scope.

| Column | Type | Meaning |
|---|---|---|
| departure_date | date | Day the train left its first station (Finnish local date), which can be outside HKI, TPE and TKU; night trains can reach these stations the next day |
| station | string | `HKI` (Helsinki), `TPE` (Tampere) or `TKU` (Turku) |
| departures | long | Scheduled departures |
| departed | long | Departures with an actual time |
| late_departures | long | Departures 5+ min late |
| avg_delay_min | double | Average departure delay of departed trains, 1 decimal |
| max_delay_min | long | Largest departure delay |
| late_pct | double | 100 * late_departures / departed, 1 decimal; null if departed = 0 |
