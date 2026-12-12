
from pyspark.sql import SparkSession
import os
import sys

# Ensure Spark workers use the same Python interpreter
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

def create_spark_session():

    spark = (
        SparkSession.builder

        .appName("Agentic-SparkOps")

        # Use all available local CPU cores
        .master("local[*]")

        # Basic Spark SQL optimizations
        .config("spark.sql.adaptive.enabled", "true")

        .config(
            "spark.sql.adaptive.coalescePartitions.enabled",
            "true"
        )

        .config(
            "spark.sql.adaptive.skewJoin.enabled",
            "true"
        )

        .config("spark.pyspark.python", sys.executable)
        .config("spark.python.worker.reuse", "true")

        # Smaller shuffle partition count for local testing
        .config("spark.sql.shuffle.partitions", "8")

        .config("spark.ui.enabled", "true")

        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    return spark


spark = create_spark_session()
