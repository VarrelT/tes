"""Small batch job to verify Spark works inside Docker."""

from pyspark.sql import SparkSession


def main() -> None:
    spark = SparkSession.builder.appName("week-11-simple-clickstream-job").getOrCreate()

    rows = [
        ("page_view", "home"),
        ("click", "product"),
        ("page_view", "search"),
        ("add_to_cart", "product"),
        ("purchase", "checkout"),
        ("click", "cart"),
    ]

    df = spark.createDataFrame(rows, ["event_type", "page"])

    print("Sample clickstream data:")
    df.show(truncate=False)

    print("Count rows by event_type:")
    df.groupBy("event_type").count().orderBy("event_type").show(truncate=False)

    spark.stop()


if __name__ == "__main__":
    main()
