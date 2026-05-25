# Week 12: Deploying Spark Jobs to a Standalone Cluster

Week 11 used Jupyter to run Spark Structured Streaming interactively in **local mode**.  
This week you will add a real Spark standalone cluster to your existing week-10 setup and submit jobs with `spark-submit`.

## Learning Objectives

By the end of this week, students should be able to:

- explain the difference between running Spark in Jupyter (local mode) and on a Spark cluster (standalone mode)
- understand what `spark-submit` does and when to use it instead of Jupyter
- **extend an existing `docker-compose.yml` with new services**
- submit a PySpark job to a Spark standalone cluster running in Docker
- observe streaming output in the terminal (console sink)

---

## Architecture

![](./assets/architecture.png)

You will extend the week-10 `docker-compose.yml` by adding `spark-master` and `spark-worker` services.

---

## Part 1 — Understanding Local Mode vs Standalone Mode

| | Week 11 (local mode) | Week 12 (standalone mode) |
|---|---|---|
| Runtime | Jupyter container, `local[*]` | Spark master + worker containers |
| How to run | Open notebook, run cells | `docker exec spark-submit ...` |
| Spark processes | Single JVM inside Jupyter | Separate master + worker processes |
| Parallelism | Threads inside one container | Tasks distributed to worker(s) |

In **local mode**, Spark runs entirely inside the Jupyter container — no separate master or worker exists.  
In **standalone mode**, the **master** manages the cluster and the **worker** executes the tasks.

---

## Part 2 — Add Spark to Your Week-10 `docker-compose.yml`

Open `module-2/week-10/docker-compose.yml` and add the two services below **before** the `networks:` key (or at the end of the `services:` block).

### Step 1 — Add `spark-master`

```yaml
  spark-master:
    image: apache/spark:4.0.0
    container_name: week10-spark-master
    depends_on:
      - kafka
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.master.Master
    environment:
      - HOME=/tmp
      - SPARK_SUBMIT_OPTS=-Duser.home=/tmp
      - KAFKA_BOOTSTRAP_SERVERS=kafka:9092
      - KAFKA_TOPIC=clickstream-events
    ports:
      - "7077:7077"
      - "8082:8080"
    volumes:
      - ../week-12/jobs:/opt/week12/jobs
      - ../week-12/checkpoints:/opt/week12/checkpoints
      - ../week-12/dashboard_data:/opt/week12/dashboard_data
```

> **Before starting:** run `chmod 777 ../week-12/checkpoints ../week-12/dashboard_data` once on the host so the `spark` user inside the container (uid=185) can write to these directories.

**What each part does:**

| Key | Purpose |
|-----|---------|
| `image: apache/spark:4.0.0` | Official Apache Spark image, same version used by the Kafka connector |
| `command: spark-class ...Master` | Tells the entrypoint to start the **master** process — required because this is the official Apache image, not Bitnami (`SPARK_MODE` is a Bitnami-only convention and is ignored here) |
| `HOME=/tmp` | Shell home for the `spark` user (default is `/nonexistent`) |
| `SPARK_SUBMIT_OPTS=-Duser.home=/tmp` | Overrides the Java `user.home` system property — Ivy uses this (not `$HOME`) to decide where to cache `--packages` JARs; without this, spark-submit crashes with `FileNotFoundException: /nonexistent/.ivy2.5.2/cache/` |
| `depends_on: kafka` | Ensures Kafka is up before Spark starts |
| `ports: 7077` | RPC port — workers and `spark-submit` connect here |
| `ports: 8082:8080` | Spark master web UI (mapped to 8082 because 8081 is already taken by strimzi-bridge) |
| `volumes: ../week-12/jobs → /opt/week12/jobs` | Mounts the job `.py` files from week-12 — path must match what the job scripts expect |
| `volumes: ../week-12/checkpoints → /opt/week12/checkpoints` | Mounts the checkpoint directory — Spark Structured Streaming writes checkpoint state here; without this mount the job crashes with `mkdir failed` |
| `volumes: ../week-12/dashboard_data → /opt/week12/dashboard_data` | Mounts the dashboard output directory — the aggregation job writes `latest_snapshot.json` here via `foreachBatch` |

### Step 2 — Add `spark-worker`

```yaml
  spark-worker:
    image: apache/spark:4.0.0
    container_name: week10-spark-worker
    depends_on:
      - spark-master
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker spark://spark-master:7077
    environment:
      - SPARK_WORKER_MEMORY=2G
      - SPARK_WORKER_CORES=2
      - KAFKA_BOOTSTRAP_SERVERS=kafka:9092
      - KAFKA_TOPIC=clickstream-events
    ports:
      - "8083:8081"
    volumes:
      - ../week-12/jobs:/opt/week12/jobs
      - ../week-12/checkpoints:/opt/week12/checkpoints
      - ../week-12/dashboard_data:/opt/week12/dashboard_data
```

**What each part does:**

| Key | Purpose |
|-----|---------|
| `command: spark-class ...Worker` | Starts the container as a **worker** and registers it with the master — the master URL is passed as an argument directly to the class |
| `SPARK_WORKER_MEMORY=2G` | Maximum memory this worker offers to the cluster |
| `SPARK_WORKER_CORES=2` | Number of CPU cores this worker offers |
| `ports: 8083:8080` | Spark worker web UI |
| `volumes: ../week-12/jobs` | Same job files also available on the worker |

### Step 3 — Final `docker-compose.yml` structure

After your edits, the `services:` block should contain these services in order:

```
services:
  kafka
  kafka-ui
  strimzi-bridge
  jupyter
  spark-master      ← added by you
  spark-worker      ← added by you
```

---

## Part 3 — Start the Updated Stack

```bash
cd module-2/week-10
docker compose up
```

Wait until all containers are running, then verify:

```bash
docker compose ps
```

Expected containers:

| Container | Port |
|-----------|------|
| `week10-kafka` | 9092, 29092 |
| `week10-kafka-ui` | 8080 |
| `week10-strimzi-bridge` | 8081 |
| `jupyter` | 8888 |
| `week10-spark-master` | 7077, 8082 |
| `week10-spark-worker` | 8083 |

Open the Spark master UI: http://localhost:8082

![](./assets/spark-master.png)

You should see **1 worker** registered with 2 cores and 2.0 GB RAM.

Open the Spark worker UI: http://localhost:8083

![](./assets/spark-worker.png)

---

## Part 4 — Create the Kafka Topic

Skip this step if the topic `clickstream-events` already exists from a previous week.

```bash
docker exec week10-kafka ./bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --create \
  --topic clickstream-events \
  --partitions 3 \
  --replication-factor 1
```

Verify:

```bash
docker exec week10-kafka ./bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --list
```

---

## Part 5 — Start the Clickstream Producer

Open a **new terminal** and run the producer from week-10:

```bash
cd module-2/week-10
python3 demo/producer_clickstream.py
```

This sends one event per second to `clickstream-events`. Keep it running in the background.

---

## Part 6 — Submit Job A: Read Raw Events

This job reads the raw Kafka stream and prints parsed rows to the console.

```bash
docker exec -it week10-spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.0 \
  /opt/week12/jobs/spark_read_clickstream_raw.py
```

Expected output (every micro-batch):

![](./assets/spark-submit-raw.png)

Stop the job with `Ctrl+C`.

> **Difference from Week 11:** The notebook used a `memory` sink. This job uses a `console` sink and adds `awaitTermination()` so it keeps running until you stop it.

---

## Part 7 — Submit Job B: Aggregation

This job groups events by `event_type`, counts them, and prints results to the console every 10 seconds.

```bash
docker exec -it week10-spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.0 \
  /opt/week12/jobs/spark_clickstream_aggregation_simple.py
```

Expected output (every 10 seconds):

![](./assets/spark-submit-aggregation.png)


You can stop the job with `Ctrl+C` (not necessary).

> **Difference from Week 11:** The notebook used a `memory` sink. This job uses `foreachBatch` with a 10-second trigger.

---

## Part 8 — How `spark-submit` Connects to the Cluster

```
spark-submit
  --master spark://spark-master:7077   ← connect to the standalone master
  --packages <maven-coords>            ← download Kafka connector JAR at runtime
  /opt/week12/jobs/job.py                     ← your Python script
```

The `--deploy-mode client` (default) means the **driver** runs in the container where you call `spark-submit`.  
**Executors** run on the worker node.  
For streaming jobs, the driver stays alive until you stop it with `Ctrl+C`.

---

## Part 9 — Monitoring the Cluster

| UI | URL | What to check |
|----|-----|---------------|
| Spark Master | http://localhost:8082 | Workers registered, Running/Completed applications |
| Spark Worker | http://localhost:8083 | Executor processes, memory used |
| Kafka UI | http://localhost:8080 | Topic lag, messages per second |

While a job is running, the **Running Applications** tab on the master UI shows the active streaming query.

![](./assets/running-job-spark.png)

---

## Part 10 — Add Streamlit to `docker-compose.yml`

The Streamlit dashboard reads JSON files written by Job B and displays live event-type counts.  
Add the following service to `module-2/week-10/docker-compose.yml`:

```yaml
  streamlit:
    build: ../week-12/dashboard
    container_name: week10-streamlit
    depends_on:
      - spark-master
    ports:
      - "8501:8501"
    volumes:
      - ../week-12/dashboard_data:/app/dashboard_data
    environment:
      - DASHBOARD_DIR=/app/dashboard_data
```

**What each part does:**

| Key | Purpose |
|-----|---------|
| `build: ../week-12/dashboard` | Builds the image from the `Dockerfile` in week-12's dashboard directory — no pre-built image exists, Docker compiles it on first `docker compose up --build` |
| `depends_on: spark-master` | Keeps startup order predictable — Streamlit can show a "waiting" message even before data arrives |
| `ports: 8501:8501` | Streamlit default port |
| `volumes: ../week-12/dashboard_data → /app/dashboard_data` | Shared bind mount with spark-master — Spark writes JSON here, Streamlit reads it on every refresh |
| `DASHBOARD_DIR` | Tells `app.py` where to find `latest_snapshot.json` and `history.jsonl` |

---

## Part 11 — What Is Inside the Dashboard Image

The image is built from `module-2/week-12/dashboard/` which contains three files:

**`Dockerfile`**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
```

**`requirements.txt`**
```
streamlit==1.44.1
pandas==2.2.3
```

**`app.py`** reads two files from the shared `dashboard_data/` directory:

| File | Written by | Read by | Content |
|------|-----------|---------|---------|
| `latest_snapshot.json` | Spark (`foreachBatch`) | Streamlit | Latest batch rows — `event_type` + `count` for every type |
| `history.jsonl` | Spark (`foreachBatch`) | Streamlit | One JSON line appended per batch — used for the line chart |

---

## Part 12 — Data Flow: Spark → Dashboard

```
Spark aggregation job (Job B)
  └─ foreachBatch() fires every 10 seconds
       ├─ overwrites  dashboard_data/latest_snapshot.json
       └─ appends to  dashboard_data/history.jsonl

Streamlit app.py
  ├─ reads latest_snapshot.json  → bar chart + total events metric
  ├─ reads history.jsonl         → line chart (total events per batch)
  └─ auto-refreshes every 5s
```

The `dashboard_data/` folder is a **bind mount** — both containers see the same files on the host filesystem. Streamlit does not connect to Spark or Kafka directly.

---

## Part 13 — Start and View the Dashboard

Because `streamlit` uses `build:` instead of `image:`, you must pass `--build` the first time:

```bash
cd module-2/week-10
docker compose up --build
```

On subsequent runs `--build` is not required unless you change `app.py`, `requirements.txt`, or `Dockerfile`.

Verify the container is running:

```bash
docker compose ps streamlit
```

Open the dashboard: http://localhost:8501

![](./assets/dashboard-clickstream.png)

If no snapshot exists yet you will see a warning — start Job B first (Part 7), then refresh.

The dashboard shows:
- **Batch ID** and **updated_at** from the latest snapshot
- **Total events (cumulative)** across all event types
- **Bar chart**: current counts by `event_type`
- **Line chart**: total events over batch history
- **Table**: current snapshot rows and full batch history

---

## Cleanup

```bash
cd module-2/week-10
docker compose down

# Remove Spark checkpoints and dashboard output
rm -rf ../week-12/checkpoints/*
rm -f  ../week-12/dashboard_data/latest_snapshot.json ../week-12/dashboard_data/history.jsonl
```

---

## References

- [Apache Spark Docker image (apache/spark-docker)](https://github.com/apache/spark-docker) — official Dockerfile and entrypoint for `apache/spark:4.0.0`
- [Apache Spark Standalone Mode](https://spark.apache.org/docs/latest/spark-standalone.html) — `spark-submit --master spark://...` and standalone cluster setup
- [spark-sql-kafka-0-10_2.13 on Maven Central](https://central.sonatype.com/artifact/org.apache.spark/spark-sql-kafka-0-10_2.13) — confirms `4.0.0` artifact availability for Spark 4.0.0 + Scala 2.13
- **Chambers, B. & Zaharia, M. (2018). *Spark: The Definitive Guide*. O'Reilly Media.**
  - Chapter 3 — introduces `spark-submit` as the tool for running production Spark applications
  - Chapter 15 — execution modes (cluster, client, local) and the full lifecycle of a Spark Application
  - Chapter 16 — PySpark application structure, complete `spark-submit` flag reference including `--packages`
