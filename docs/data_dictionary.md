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
Columns for bronze_trains, silver, quality and gold tables are added here when each step is built.
