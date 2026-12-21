from datetime import date, datetime, timedelta

from fmi.gold import build_legs

# Same columns and types as Silver, so build_legs sees what it sees in Databricks.
COLUMNS = ("departure_date date, train_number long, train_type string, "
           "train_cancelled boolean, station string, event_type string, "
           "scheduled_at timestamp, actual_at timestamp, delay_min long")
DAY = date(2026, 12, 1)


# Helper: builds one stop-event row, so each test row is one short line.
def stop(train, station, event, hh_mm, delay):
    h, m = map(int, hh_mm.split(":"))
    scheduled = datetime(2026, 12, 1, h, m)
    # actual time = scheduled + delay; timedelta handles going past :59.
    actual = scheduled + timedelta(minutes=delay)
    return (DAY, train, "IC", False, station, event, scheduled, actual, delay)


def test_on_time_rule_edge(spark):
    # Arrange: 2 trains HKI -> TPE, one each side of the 5-minute rule.
    stops = spark.createDataFrame([
        stop(1, "HKI", "DEPARTURE", "08:00", 0),
        stop(1, "TPE", "ARRIVAL", "09:30", 6),   # 6 min late -> not on time
        stop(2, "HKI", "DEPARTURE", "10:00", 0),
        stop(2, "TPE", "ARRIVAL", "11:30", 4),   # 4 min late -> on time
    ], COLUMNS)

    # Act: run the real function; collect() brings the result rows into Python.
    legs = {r.train_number: r for r in build_legs(stops).collect()}

    # Assert: route is built right, and each train lands on its side of the rule.
    assert legs[1].route == "HKI-TPE"
    assert legs[1].on_time is False
    assert legs[2].on_time is True
