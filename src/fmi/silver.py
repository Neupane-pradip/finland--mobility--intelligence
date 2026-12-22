from pyspark.sql import DataFrame
from pyspark.sql import functions as F

# Same station list Gold uses: one copy, so Silver and Gold can't disagree.
from fmi.gold import STATIONS

# One Silver row = one stop event; MERGE matches on these, quality checks them.
SILVER_KEY = ["departure_date", "train_number", "station", "event_type", "scheduled_at"]

TRAIN = ["departure_date", "train_number"]


def keep_scope_trains(silver: DataFrame) -> DataFrame:
    """Keep all stop events of trains that really stop at 2+ scope stations."""
    in_scope = (
        silver
        # Real stops only: passing through a station doesn't link it.
        .where(F.col("station").isin(STATIONS) & F.col("train_stopping"))
        .groupBy(*TRAIN)
        .agg(F.countDistinct("station").alias("scope_stations"))
        .where(F.col("scope_stations") >= 2)
    )
    # left_semi: keep silver rows whose train is in in_scope; adds no columns.
    return silver.join(in_scope, TRAIN, "left_semi")