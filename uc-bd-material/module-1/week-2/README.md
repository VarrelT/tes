## Hadoop Installation Guide

Checkout to main branch

```bash

git checkout main

# or 

git switch main

```

Pull week-2 material from remote repository

```bash
git fetch 

git pull
```

Once the repository is pulled, create new branch

```bash
git checkout -b week-2/your-name

# or 

git switch -c week-2/your-name
```


Make sure you're in the hdfs directory

```bash
cd module-1/week-2/hdfs
```

**Make scripts executable**:
```bash
# Make sure you're in the hdfs directory
cd hdfs
chmod +x start-hdfs.sh init-datanode.sh
```


### Step 4: Start Hadoop Cluster

```bash
# Start the cluster (from parent directory)
docker compose up

# Or if running from `module-1/week-2`:
# docker compose -f hdfs/docker-compose.yaml up
```

### Step 5: Verify Installation

#### Check Running Containers

To check running containers, open other terminal and run this command

```bash
docker ps
```


#### Check Logs

```bash
# NameNode logs
docker logs namenode

# DataNode logs
docker logs datanode1

```

**Look for**:
- on logs of NameNode, look for: `NameNode RPC up at: namenode/172.x.x.x:9000`
- on logs of DataNode, look for: `Successfully sent block report ...`

#### Access Web UIs

Open your browser and navigate to:

| Component | URL | Description |
|-----------|-----|-------------|
| **NameNode UI** | http://localhost:9870 | HDFS cluster overview, file browser |
| **DataNode UI** | http://localhost:9864 | DataNode status and blocks |
| **Jupyter Notebook** | http://localhost:8888 | Interactive coding environment |

## Basic HDFS Command

### Create Test Directory

```bash
# Create a directory in HDFS
docker exec -it namenode hdfs dfs -mkdir -p /user/root/test

# List HDFS root directory
docker exec -it namenode hdfs dfs -ls /

# Expected output:
# drwxr-xr-x   - root supergroup          0 2024-xx-xx /user
```

Otherwise, you can execute the `hdfs` create directory command inside `Namenode` container from docker-desktop app.

First, find `Namenode` container 

![](./assets/dd-nn.png)


Then go to `Exec` tab and run the `hdfs` command

![](./assets/dd-nn-exec.png)


### Create and Upload Test File

On your local terminal, under folder `hdfs`, create a test file 
```bash
echo "Hello Hadoop!" > test.txt
echo "This is a test file for HDFS." >> test.txt
echo "Big Data is awesome!" >> test.txt
```

Then copy file from your local system into NameNode container
```bash
docker cp test.txt namenode:/tmp/
```

Upload from NameNode container to HDFS through terminal

```bash
# Upload to HDFS
docker exec -it namenode hdfs dfs -put /tmp/test.txt /user/root/test/

# Verify upload
docker exec -it namenode hdfs dfs -ls /user/root/test/

# Read the file from HDFS
docker exec -it namenode hdfs dfs -cat /user/root/test/test.txt
```

Otherwise, you can execute the `hdfs` upload command inside `Namenode` container from docker-desktop app.

![](./assets/dd-nn-put.png)


### Check HDFS Storage Report

```bash
docker exec -it namenode hdfs dfsadmin -report
```