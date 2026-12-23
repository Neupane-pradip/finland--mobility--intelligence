from fmi.table_docs import comment_sql, parse_dictionary

# Same shape as docs/data_dictionary.md: heading, text, column table, a note after it.
SAMPLE = """# Data Dictionary

### gold_route_daily (`workspace.fmi.gold_route_daily`)
One row = one route on one day.

| Column | Type | Meaning |
|---|---|---|
| route | string | `from_station-to_station`, e.g. `HKI-TPE` |
| departure_date | date | Train's departure date |

Never average on_time_pct.

## Other section
| not | a | column |
"""


def test_parse_keeps_columns_and_notes_after_the_table():
    # Act
    docs = parse_dictionary(SAMPLE)

    # Assert: only the ### table section; backticks gone; the note after the table kept.
    assert list(docs) == ["workspace.fmi.gold_route_daily"]
    doc = docs["workspace.fmi.gold_route_daily"]
    assert doc["columns"] == {
        "route": "from_station-to_station, e.g. HKI-TPE",
        "departure_date": "Train's departure date",
    }
    assert doc["description"] == "One row = one route on one day. Never average on_time_pct."


def test_comment_sql_escapes_quotes():
    # Arrange
    doc = parse_dictionary(SAMPLE)["workspace.fmi.gold_route_daily"]

    # Act
    statements = comment_sql("workspace.fmi.gold_route_daily", doc)

    # Assert: one table comment plus one per column; the apostrophe can't end the string.
    assert len(statements) == 3
    assert statements[2] == (
        "ALTER TABLE workspace.fmi.gold_route_daily ALTER COLUMN departure_date "
        "COMMENT 'Train\\'s departure date'"
    )
