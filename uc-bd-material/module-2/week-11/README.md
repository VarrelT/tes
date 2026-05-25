# Week 11: Kafka + Spark Structured Streaming with Clickstream Data

This week extends the Kafka lab from week 10. Instead of producing a new dataset, we will reuse the same clickstream events generated in [module-2/week-10/demo/producer_clickstream.py](../week-10/demo/producer_clickstream.py).

The focus this week is not Kafka setup from zero again. The focus is how Spark Structured Streaming reads data from Kafka, processes the clickstream stream, and writes results into different outputs.

## Learning Objectives

By the end of this week, students should be able to:

- explain how Spark Structured Streaming fits after Kafka in a streaming pipeline
- install and run Spark in Docker Compose
- run a simple Spark job to verify the Spark environment
- read clickstream events from Kafka using `readStream`
- parse clickstream JSON events into Spark columns
- count clickstream events by `event_type`
- write streaming output into console, files, memory, and dashboard snapshot
- explain the difference between `append`, `update`, and `complete` output modes

## 1. Relationship with Week 10

Week 10 already introduced:

- Kafka basics
- Docker Compose for Kafka
- topic creation
- clickstream producer

Week 11 continues from that lab and uses the same event stream:

- topic: `clickstream-events`
- producer: `module-2/week-10/demo/producer_clickstream.py`

This means students do not need a new dataset. They can keep using the week 10 clickstream producer.

## 2. Architecture for This Week

![](./assets/architecture.png)

The producer sends events continuously into Kafka. Spark reads those events as a stream, parses the clickstream schema, groups by `event_type`, and produces live aggregate results.

## 3. Step 1 - Start Kafka and Spark in Docker Compose

This folder includes a combined Docker Compose file for Kafka and Spark so the full lab can run from week 11 directly.

Move into the folder:

```bash
cd module-2/week-10
```

Add jupyter service in docker-compose.yml

```yaml
services: 
    ....

  jupyter:
    # image: quay.io/jupyter/pyspark-notebook:spark-4.0.0
    image: quay.io/jupyter/pyspark-notebook
    container_name: jupyter
    command: start-notebook.sh --NotebookApp.token='' --NotebookApp.password=''
    ports:
      - 8888:8888
    environment:
      # - PYSPARK_SUBMIT_ARGS=--packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.0 pyspark-shell
      - PYSPARK_SUBMIT_ARGS=--packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.1 pyspark-shell
      - KAFKA_BOOTSTRAP_SERVERS=kafka:9092
      - KAFKA_TOPIC=clickstream-events
    volumes:
      - ../week-11/notebook/work:/home/jovyan/notebook/work
      - ../week-11/notebook/data:/home/jovyan/notebook/data
    depends_on:
      - kafka
```

Now we have 4 services: 
- kafka
- kafka-ui
- strimzi-bridge
- jupyter


Let's start the services:

```bash
docker compose up
```

Open other terminal, then check service status:

```bash
docker compose ps
```

UIs:

- Kafka UI: `http://localhost:8080`

![](./assets/kafka-ui.png)


## 4. Step 2 - Create the Kafka Topic

Skip this part if topic `clickstream-events` has already exist in kafka. If not, follow the next step.

Use the same topic name as week 10 : `clickstream-events`

List topics:

```bash
docker compose exec kafka ./bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --list
```

Describe the topic:

```bash
docker compose exec kafka ./bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --describe \
  --topic clickstream-events
```

## 5. Step 3 - Produce the Same Clickstream Dataset from Week 10

Open a new terminal, make sure you are in `module-2/week-10/`. Then run the existing producer from week 10:

```bash
python3 demo/producer_clickstream.py
```

Important notes:

- this producer sends JSON clickstream events into Kafka
- topic name is `clickstream-events`
- keep this producer running during the Spark demo

Example event:

```json
{
  "event_id": "3df1e244-0a8b-4c42-a46d-9afbf2d3a8d0",
  "user_id": "user-004",
  "session_id": "45e95834-0ec7-4e2a-bff3-15eafdf2dce2",
  "page": "product",
  "event_type": "page_view",
  "device_type": "mobile",
  "source": "ads",
  "event_time": "2026-05-03T09:10:15"
}
```

Important fields for this week:

- `event_type`
- `page`
- `device_type`
- `source`
- `event_time`

## 6. Step 4 - Run a Simple Spark Job

For development, use Jupyter instead of running every experiment with `spark-submit`.

Why Jupyter is useful in this lab:

- run Spark code one cell at a time
- inspect schema and intermediate DataFrames
- start simple streaming queries first, then add aggregation
- use memory sink plus SQL queries for easier classroom demos
- debug Kafka connection problems faster than editing and rerunning a full script

The Jupyter service is defined in `module-2/week-10/docker-compose.yml`.

Open Jupyter:

```text
http://localhost:8888
```

The notebook files for this week are available in:

```text
module-2/week-11/notebook/work
```

## 7. Step 5 - Notebook and Script Overview

This folder contains both `.py` scripts and simple `.ipynb` notebooks.

The idea is:

- use notebooks during development and teaching
- use `.py` scripts when you want a repeatable `spark-submit` job

### A. `spark_simple_job`

Purpose:

- smallest Spark batch example in this folder
- confirm Spark session creation works
- create a tiny DataFrame and group by `event_type`

Use it for:

- first environment check
- showing basic DataFrame operations before streaming

Notebook version:

- [spark_simple_job.ipynb](./notebook/work/spark_simple_job.ipynb)

### B. `spark_read_clickstream_raw`

Purpose:

- first Structured Streaming example
- read clickstream events from Kafka
- cast Kafka `value` to string
- parse JSON into Spark columns

Use it for:

- explaining `spark.readStream.format("kafka")`
- showing the raw event structure before aggregation

Notebook version:

- [spark_read_clickstream_raw.ipynb](./notebook/work/spark_read_clickstream_raw.ipynb)

This notebook uses a memory sink so students can inspect rows with SQL in Jupyter.

### C. `spark_clickstream_aggregation_simple`

Purpose:

- simplest aggregation example for week 11
- group clickstream rows by `event_type`
- inspect counts in Jupyter
- also print aggregate results to the console

Use it for:

- introducing streaming aggregation
- explaining why aggregation uses `complete` output mode in small demos

This file is notebook-only and intentionally simpler than the main consumer script.

## 8. Step 6 - Start with the Simple Batch Notebook

Open:

- [spark_simple_job.ipynb](./notebook/work/spark_simple_job.ipynb)

This notebook:

- creates a small clickstream DataFrame
- groups rows by `event_type`
- prints counts

Example outputs:

- sample clickstream DataFrame

![](./assets/small-clickstream-df.png)

- grouped counts

![](./assets/small-clickstream-groupby.png)

- final result

![](./assets/small-clickstream-result.png)

This confirms:

- Spark is installed correctly
- the notebook kernel can create a Spark session
- the mounted week 11 folder is accessible

## 9. Step 7 - Read Raw Clickstream Events in Jupyter

Open:

- [spark_read_clickstream_raw.ipynb](./notebook/work/spark_read_clickstream_raw.ipynb)

This notebook demonstrates:

- `spark.readStream.format("kafka")`
- subscribe to `clickstream-events`
- cast Kafka `value` into string
- parse JSON into Spark columns
- inspect results with a memory sink

Core pattern:

```python
spark.readStream.format("kafka")
```

This is the main entry point for reading Kafka data in Spark Structured Streaming.

## 10. Step 8 - Run a Very Simple Aggregation

Open:

- [spark_clickstream_aggregation_simple.ipynb](./notebook/work/spark_clickstream_aggregation_simple.ipynb)

This notebook:

- reads the clickstream topic
- parses JSON rows
- groups by `event_type`
- writes one query to memory
- writes another query to the console

Example question:

```text
How many page_view, click, add_to_cart, and purchase events have arrived so far?
```

This is the easiest place to introduce:

- streaming aggregation
- `groupBy(...).count()`
- why `complete` mode is useful for small teaching examples

Result: 

![](./assets/aggr-console-complete.png)


## 11. Step 9 - Output Modes

Output mode controls how Spark writes results to the sink.

### A. `append`

Meaning:

- only new final rows are written

Use case:

- file output
- event-time windows with watermark

In this lab:

- good for `json` and `parquet`

### B. `update`

Meaning:

- only changed rows are written in each trigger

Use case:

- live counters
- dashboard refresh
- interactive monitoring

In this lab:

- good for `console` and `dashboard`

### C. `complete`

Meaning:

- the whole result table is written every trigger

Use case:

- teaching
- debugging
- small aggregation tables

In this lab:

- good for notebook demos and small memory tables

### Quick summary

- `append`: only finished new rows
- `update`: only changed rows
- `complete`: full table every time
