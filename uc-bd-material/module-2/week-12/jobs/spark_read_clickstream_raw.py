"""Read raw clickstream events from Kafka and print them to the console.

Converted from week-11 notebook spark_read_clickstream_raw.ipynb for
deployment via spark-submit on the standalone Spark cluster.

Run:
    docker exec -it week12-spark-master /opt/spark/bin/spark-submit \\
      --master spark://spark-master:7077 \\
      --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.0 \\
      /opt/week12/jobs/spark_read_clickstream_raw.py
"""

import os

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StringType
from pyspark.sql.types import StructField
from pyspark.sql.types import StructType


def build_schema() -> StructType:
    return StructType(
        [
            StructField("event_id", StringType(), True),
            StructField("user_id", StringType(), True),
            StructField("session_id", StringType(), True),
            StructField("page", StringType(), True),
            StructField("event_type", StringType(), True),
            StructField("device_type", StringType(), True),
            StructField("source", StringType(), True),
            StructField("event_time", StringType(), True),
        ]
    )


def main() -> None:
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    topic = os.getenv("KAFKA_TOPIC", "clickstream-events")
    checkpoint_dir = os.getenv("CHECKPOINT_DIR", "/opt/week12/checkpoints/raw")

    spark = (
        SparkSession.builder.appName("week-12-read-clickstream-raw").getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    kafka_df = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", bootstrap_servers)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .load()
    )

    parsed_df = (
        kafka_df.selectExpr(
            "CAST(key AS STRING) AS kafka_key",
            "CAST(value AS STRING) AS raw_json",
            "timestamp AS kafka_timestamp",
        )
        .select(
            "kafka_key",
            "raw_json",
            "kafka_timestamp",
            F.from_json("raw_json", build_schema()).alias("event"),
        )
        .select(
            "kafka_key",
            "kafka_timestamp",
            "event.user_id",
            "event.page",
            "event.event_type",
            "event.device_type",
            "event.source",
            "event.event_time",
        )
    )

    query = (
        parsed_df.writeStream.outputMode("append")
        .format("console")
        .option("truncate", "false")
        .option("numRows", "20")
        .option("checkpointLocation", checkpoint_dir)
        .start()
    )

    query.awaitTermination()


if __name__ == "__main__":
    main()
