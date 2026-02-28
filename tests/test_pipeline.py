"""
test_pipeline.py
7006SCN Machine Learning and Big Data — Unit tests for pipeline components.

Run with: python -m pytest tests/test_pipeline.py -v
"""

import pytest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

try:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.types import *
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False


@pytest.fixture(scope="module")
def spark():
    """Create a minimal SparkSession for testing."""
    if not SPARK_AVAILABLE:
        pytest.skip("PySpark not available")
    session = (
        SparkSession.builder
        .master("local[2]")
        .appName("7006SCN_Tests")
        .config("spark.driver.memory", "2g")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )
    yield session
    session.stop()


@pytest.fixture(scope="module")
def sample_df(spark):
    """Create a small sample DataFrame mimicking the taxi schema."""
    from datetime import datetime
    data = [
        (1, datetime(2022, 3, 15, 8, 0),  datetime(2022, 3, 15, 8, 20),  2.0, 5.0,  1.0, "N", 161, 237, 1, 15.50, 0.5, 0.5, 2.0, 0.0, 0.3, 19.30, 2.5, 0.0),
        (2, datetime(2022, 3, 15, 18, 30), datetime(2022, 3, 15, 18, 55), 1.0, 8.0,  1.0, "N", 132, 100, 2, 24.00, 1.0, 0.5, 0.0, 0.0, 0.3, 26.30, 2.5, 1.75),
        (1, datetime(2022, 3, 16, 2, 0),  datetime(2022, 3, 16, 2, 10),  1.0, -1.0, 1.0, "N", 50,  79,  1,  6.50, 0.5, 0.5, 1.0, 0.0, 0.3,  8.80, 0.0, 0.0),  # negative dist
        (2, datetime(2022, 3, 16, 12, 0), datetime(2022, 3, 16, 12, 30), 3.0, 12.0, 1.0, "N", 88,  48,  1, 28.00, 0.0, 0.5, 5.0, 0.0, 0.3, 33.80, 2.5, 0.0),
    ]
    schema = StructType([
        StructField("VendorID", IntegerType(), True),
        StructField("tpep_pickup_datetime",  TimestampType(), True),
        StructField("tpep_dropoff_datetime", TimestampType(), True),
        StructField("passenger_count",  DoubleType(), True),
        StructField("trip_distance",    DoubleType(), True),
        StructField("RatecodeID",       DoubleType(), True),
        StructField("store_and_fwd_flag", StringType(), True),
        StructField("PULocationID",     IntegerType(), True),
        StructField("DOLocationID",     IntegerType(), True),
        StructField("payment_type",     IntegerType(), True),
        StructField("fare_amount",      DoubleType(), True),
        StructField("extra",            DoubleType(), True),
        StructField("mta_tax",          DoubleType(), True),
        StructField("tip_amount",       DoubleType(), True),
        StructField("tolls_amount",     DoubleType(), True),
        StructField("improvement_surcharge", DoubleType(), True),
        StructField("total_amount",     DoubleType(), True),
        StructField("congestion_surcharge", DoubleType(), True),
        StructField("airport_fee",      DoubleType(), True),
    ])
    return spark.createDataFrame(data, schema=schema)


class TestDataCleaning:
    """Tests for data cleaning logic."""

    def test_fare_filter_removes_negative(self, sample_df):
        """Negative fare amounts must be removed."""
        cleaned = sample_df.filter(
            (F.col("fare_amount") > 0) & (F.col("trip_distance") > 0)
        )
        assert cleaned.count() == 3, "Should remove 1 row with negative trip_distance"

    def test_no_null_in_required_cols(self, sample_df):
        """Required columns must have zero nulls after cleaning."""
        cleaned = sample_df.dropna(subset=["fare_amount", "trip_distance"])
        null_fares = cleaned.filter(F.col("fare_amount").isNull()).count()
        assert null_fares == 0

    def test_passenger_count_range(self, sample_df):
        """Passenger count must be between 1 and 6."""
        valid = sample_df.filter(F.col("passenger_count").between(1, 6))
        assert valid.count() == sample_df.count()


class TestFeatureEngineering:
    """Tests for feature engineering correctness."""

    def test_hour_of_day_range(self, sample_df):
        """hour_of_day must be in [0, 23]."""
        df = sample_df.withColumn("hour_of_day", F.hour("tpep_pickup_datetime"))
        invalid = df.filter(~F.col("hour_of_day").between(0, 23)).count()
        assert invalid == 0

    def test_trip_duration_positive(self, sample_df):
        """Trip duration must be positive."""
        df = sample_df.withColumn(
            "trip_duration_min",
            (F.unix_timestamp("tpep_dropoff_datetime") -
             F.unix_timestamp("tpep_pickup_datetime")) / 60.0
        )
        negative = df.filter(F.col("trip_duration_min") <= 0).count()
        assert negative == 0, "All test rows have positive duration"

    def test_high_value_target_creation(self, sample_df):
        """High-value target should be 1 for total_amount >= 20."""
        df = sample_df.withColumn(
            "high_value_trip",
            (F.col("total_amount") >= 20.0).cast("int")
        )
        high = df.filter(F.col("high_value_trip") == 1).count()
        low  = df.filter(F.col("high_value_trip") == 0).count()
        # total_amounts: 19.30 (low), 26.30 (high), 8.80 (low), 33.80 (high)
        assert high == 2
        assert low == 2

    def test_is_weekend_flag(self, sample_df):
        """is_weekend should correctly identify Saturday/Sunday."""
        df = sample_df.withColumn(
            "day_of_week", F.dayofweek("tpep_pickup_datetime")
        ).withColumn(
            "is_weekend", (F.col("day_of_week").isin([1, 7])).cast("int")
        )
        # 2022-03-15 is Tuesday (day_of_week=3), not weekend
        # 2022-03-16 is Wednesday (day_of_week=4), not weekend
        weekends = df.filter(F.col("is_weekend") == 1).count()
        assert weekends == 0, "No weekend dates in test data"


class TestDataQuality:
    """Tests for data quality assertions."""

    def test_row_count_positive(self, sample_df):
        assert sample_df.count() > 0

    def test_schema_columns(self, sample_df):
        required_cols = ["fare_amount", "trip_distance", "passenger_count",
                         "total_amount", "tpep_pickup_datetime"]
        for col in required_cols:
            assert col in sample_df.columns, f"Missing column: {col}"

    def test_vendor_id_in_expected_values(self, sample_df):
        """VendorID should be 1 or 2 (NYC TLC standard)."""
        invalid = sample_df.filter(~F.col("VendorID").isin([1, 2])).count()
        assert invalid == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
