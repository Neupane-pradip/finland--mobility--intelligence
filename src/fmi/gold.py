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