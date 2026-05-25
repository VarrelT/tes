# Introduction to NLP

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
    - ../../../module-2/week-6/notebooks:/home/jovyan/work
    - ../../../module-2/week-6/jupyter_data:/home/jovyan/data
```

### With this:

```yml
jupyter:
  volumes:
    - ../../../module-2/week-7/notebooks:/home/jovyan/work
    - ../../../module-2/week-7/jupyter_data:/home/jovyan/data
```

---

### Why?

This change mounts data from:

* `module-2/week-7/notebooks` → `/home/jovyan/work`
* `module-2/week-7/jupyter_data` → `/home/jovyan/data`

This allows your Jupyter environment to directly access datasets and notebooks from Module 2.

---

## Start HDFS and Jupyter Services Using Makefile

In your terminal, navigate to:

```bash
module-1/week-4/hdfs
```

To simplify running multiple Docker commands manually (HDFS, Hive, Jupyter), we use a Makefile.

A Makefile acts as a shortcut tool that groups multiple commands into a single, easy-to-run instruction.

Instead of running several long commands, 

```bash
docker compose up -d namenode datanode1
docker compose up -d hive-metastore
docker compose up -d jupyter
```

you can simply execute: `make start`

To view the list of available commands, run: `make help`

You should see:

```bash
Available commands:

make start          Start the full stack (HDFS + Hive + Jupyter)
make stop           Stop and remove all containers
make status         Show which containers are running

Start services one by one:
make start-hdfs     Start HDFS only (NameNode + DataNodes)
make start-hive     Start Hive only (DB + Metastore + Server)
make start-jupyter  Start Jupyter Notebook only
```

---

## Verify HDFS is Running

Open the following URL in your browser:

```text
http://localhost:9870/explorer.html
```

You should see the HDFS file browser.

---

## Access Jupyter

Open:

```text
http://localhost:8888
```
