# Data Transformation with RDD

Navigate to:

```bash
module-1/week-4/hdfs
```

---

## Update Volume Mounts

Modify the `docker-compose.yml` file.

### Replace this:

```yml
jupyter:
  volumes:
    - ./notebooks:/home/jovyan/work
    - ./jupyter_data:/home/jovyan/data
```

### With this:

```yml
jupyter:
  volumes:
    - ../../../module-2/week-6/notebooks:/home/jovyan/work
    - ../../../module-2/week-6/jupyter_data:/home/jovyan/data
```

### Why?

This change mounts data from:

* `module-2/week-6/notebooks` → `/home/jovyan/work`
* `module-2/week-6/jupyter_data` → `/home/jovyan/data`

So your Jupyter environment can directly access datasets and notebooks from Module 2.

---

## Start HDFS and Jupyter Services

Run the following command to start HDFS components:

```bash
# Start NameNode and DataNode
docker compose up -d namenode datanode1
```

### Verify HDFS is running

Open:

```
http://localhost:9870/explorer.html
```

You should see the HDFS file browser.

---

## Start Hive Services

Start Hive in the correct order to avoid initialization issues:

```bash
# Start PostgreSQL (Hive Metastore DB) and Hive Metastore
docker compose up -d hive-metastore-postgresql hive-metastore

# Start HiveServer2 and CLI tools
docker compose --profile tool up -d hiveserver2 hive-cli
```

---

## Start Jupyter Notebook

```bash
docker compose up --build jupyter
```

---

## Access Jupyter

Open your browser:

```
http://localhost:8888
```
