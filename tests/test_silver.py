from datetime import date

from fmi.silver import keep_scope_trains

# Only the columns keep_scope_trains reads; Spark doesn't need the rest for this test.
COLUMNS = "departure_date date, train_number long, station string, train_stopping boolean"
DAY = date(2026, 12, 1)


def test_keeps_trains_stopping_at_two_scope_stations(spark):
    # Arrange: train 1 stops at HKI and TPE (in scope).
    # Train 2 stops at HKI but only passes TPE, so it links just 1 station (out).
    silver = spark.createDataFrame([
        (DAY, 1, "HKI", True),
        (DAY, 1, "PSL", True),   # non-scope stop: kept too, it belongs to an in-scope train
        (DAY, 1, "TPE", True),
        (DAY, 2, "HKI", True),
        (DAY, 2, "TPE", False),  # passing through, not a stop
    ], COLUMNS)

    # Act: filter to in-scope trains.
    kept = keep_scope_trains(silver)

    # Assert: all 3 rows of train 1 survive, nothing of train 2.
    assert sorted(r.train_number for r in kept.collect()) == [1, 1, 1]
