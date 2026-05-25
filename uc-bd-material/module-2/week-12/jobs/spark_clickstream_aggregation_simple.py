"""Aggregate clickstream events by event_type and write results to console and dashboard.

Converted from week-11 notebook spark_clickstream_aggregation_simple.ipynb for
deployment via spark-submit on the standalone Spark cluster.

Run:
    docker exec -it week12-spark-master /opt/spark/bin/spark-submit \\
      --master spark://spark-master:7077 \\
      --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.0 \\
      /opt/week12/jobs/spark_clickstream_aggregation_simple.py
"""

import json
import os
from datetime import datetime
from pathlib import Path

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


def write_dashboard_batch(batch_df, batch_id: int) -> None:
    dashboard_dir = Path(os.getenv("DASHBOARD_DIR", "/opt/week12/dashboard_data"))
    dashboard_dir.mkdir(parents=True, exist_ok=True)

    rows = [row.asDict(recursive=True) for row in batch_df.collect()]

    payload = {
        "batch_id": batch_id,
        "updated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "rows": rows,
    }

    latest_snapshot = dashboard_dir / "latest_snapshot.json"
    temp_snapshot = dashboard_dir / "latest_snapshot.json.tmp"
    temp_snapshot.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    temp_snapshot.replace(latest_snapshot)

    total_events = sum(int(r.get("count", 0)) for r in rows)
    history_record = {
        "batch_id": batch_id,
        "updated_at": payload["updated_at"],
        "total_events": total_events,
        "event_type_totals": {r["event_type"]: int(r["count"]) for r in rows if r.get("event_type")},
    }

    history_file = dashboard_dir / "history.jsonl"
    with history_file.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(history_record) + "\n")

    print()
    print("-" * 43)
    print(f"Batch: {batch_id}  |  Total events: {total_events}")
    print("-" * 43)
    batch_df.show(truncate=False)


def main() -> None:
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    topic = os.getenv("KAFKA_TOPIC", "clickstream-events")
    checkpoint_dir = os.getenv("CHECKPOINT_DIR", "/opt/week12/checkpoints/aggregation")

    spark = (
        SparkSession.builder.appName("week-12-clickstream-aggregation-simple").getOrCreate()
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
        kafka_df.selectExpr("CAST(value AS STRING) AS raw_json")
        .select(F.from_json("raw_json", build_schema()).alias("event"))
        .select("event.*")
    )

    aggregated_df = parsed_df.groupBy("event_type").count().orderBy("event_type")

    query = (
        aggregated_df.writeStream.outputMode("complete")
        .foreachBatch(write_dashboard_batch)
        .option("checkpointLocation", checkpoint_dir)
        .trigger(processingTime="10 seconds")
        .start()
    )

    query.awaitTermination()


if __name__ == "__main__":
    main()
