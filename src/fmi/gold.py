from pyspark.sql import DataFrame
from pyspark.sql import functions as F
STATIONS = ["HKI", "TPE", "TKU"]
# Under 5 minutes late at arrival counts as on time.
ON_TIME_MIN = 5

KEY = ["departure_date", "train_number"]


def build_legs(stops: DataFrame) -> DataFrame:
    """One row per train: first scope departure to last scope arrival."""
    starts = (
        stops.where(F.col("event_type") == "DEPARTURE")
        .groupBy(*KEY, "train_type", "train_cancelled")
        .agg(
            F.min_by("station", "scheduled_at").alias("from_station"),
            F.min("scheduled_at").alias("departed_at"),
        )
    )
    ends = (
        stops.where(F.col("event_type") == "ARRIVAL")
        .groupBy(*KEY)
        .agg(
            F.max_by("station", "scheduled_at").alias("to_station"),
            F.max("scheduled_at").alias("arrived_at"),
            # No actual time = the train never arrived there, so no delay either.
            F.max_by(
                F.when(F.col("actual_at").isNotNull(), F.col("delay_min")), "scheduled_at"
            ).alias("arrival_delay_min"),
        )
    )
    return (
        starts.join(ends, KEY)
        .withColumn("route", F.concat_ws("-", "from_station", "to_station"))
        # Null delay (e.g. cancelled) gives null on_time: counted, but not in on-time %.
        .withColumn("on_time", F.col("arrival_delay_min") < ON_TIME_MIN)
        .select(
            *KEY, "train_type", "train_cancelled", "route", "from_station", "to_station",
            "departed_at", "arrived_at", "arrival_delay_min", "on_time",
        )
    )

def build_routes(legs: DataFrame) -> DataFrame:
    """One row per route per day: train counts, delays and on-time %."""
    return (
        legs.groupBy("departure_date", "route")
        .agg(
            F.count("*").alias("trains"),
            # count() skips nulls: when() without otherwise() is null for non-matching rows.
            F.count(F.when(F.col("train_cancelled"), 1)).alias("cancelled"),
            # Only trains that really arrived have a delay.
            F.count("arrival_delay_min").alias("arrived"),
            F.count(F.when(F.col("on_time"), 1)).alias("on_time_trains"),
            F.round(F.avg("arrival_delay_min"), 1).alias("avg_delay_min"),
            F.max("arrival_delay_min").alias("max_delay_min"),
        )
        # A route where no train arrived has no on-time %, not a divide-by-zero error.
        .withColumn("on_time_pct", F.when(F.col("arrived") > 0,
            F.round(100 * F.col("on_time_trains") / F.col("arrived"), 1)))
    )

def build_stations(stops: DataFrame) -> DataFrame:
    """One row per scope station per day: departure counts and delays."""
    # Same rule as legs: a delay counts only if the train really left.
    real_delay = F.when(F.col("actual_at").isNotNull(), F.col("delay_min"))

    return (
        stops.where(F.col("event_type") == "DEPARTURE")
        .groupBy("departure_date", "station")
        .agg(
            F.count("*").alias("departures"),
            # count() skips nulls, so this counts only trains that really left.
            F.count(real_delay).alias("departed"),
            # Same 5-min line as on-time arrivals: 5 or more = late.
            F.count(F.when(real_delay >= ON_TIME_MIN, 1)).alias("late_departures"),
            F.round(F.avg(real_delay), 1).alias("avg_delay_min"),
            F.max(real_delay).alias("max_delay_min"),
        )
        # No train really left = no late %, not a divide-by-zero error.
        .withColumn("late_pct", F.when(F.col("departed") > 0,
            F.round(100 * F.col("late_departures") / F.col("departed"), 1)))
    )
