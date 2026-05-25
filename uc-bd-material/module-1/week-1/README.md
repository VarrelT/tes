# Hadoop with Docker - Learning Materials

## Pre-requisites

Before starting with Hadoop, ensure you have the following installed:

### 1. Git

Git is required to download and manage the course materials.

📖 **Need help with Git?** Refer to the [Git tutorial](./tutorial-git.md)

---

### 2. Docker & Docker Compose

Docker allows applications and dependencies to run consistently on any machine without complex installations.

**Why Docker for Hadoop?**
- ✅ No need to install Java, Hadoop manually
- ✅ Consistent environment across different machines
- ✅ Easy to start, stop, and reset cluster
- ✅ Isolated from your system
- ✅ Multi-node cluster simulation on single machine

📖 **Need help with Docker?** Refer to the [Docker tutorial](./tutorial-docker.md)


## Installation Guide

### Project Structure

First, let's understand the project structure:

```
uc-bd-material
└── module-1
    └── week-1
        ├── hdfs
        │   ├── docker-compose.yaml
        │   ├── hadoop_config
        │   ├── hadoop_datanode1    (will be created automatically)
        │   ├── hadoop_namenode     (will be created automatically)
        │   ├── hadoop_tmp          (will be created automatically)
        │   ├── init-datanode.sh
        │   ├── jupyter_data        (will be created automatically)
        │   ├── notebooks           (will be created automatically)
        │   ├── source_data
        │   └── start-hdfs.sh
        ├── python-docker-demo
        │   ├── app.py
        │   ├── docker-compose.yaml
        │   ├── Dockerfile
        │   └── requirements.txt
        └── README.md
```

Configuration files are located in `hdfs/hadoop_config/`:

1. **core-site.xml** - Core Hadoop configurations
2. **hdfs-site.xml** - HDFS-specific configurations
3. **mapred-site.xml** - MapReduce configurations
4. **yarn-site.xml** - YARN resource management configurations


## Hadoop Installation Guide
**Make scripts executable**:
```bash
# Make sure you're in the hdfs directory
cd hdfs
chmod +x start-hdfs.sh init-datanode.sh
```


### Step 4: Start Hadoop Cluster

```bash
# Make sure you're in the hdfs directory
cd module-1/week-1/hdfs

# Start the cluster (from parent directory)
docker compose up

# Or if running from `module-1/week-1`:
# docker compose -f hdfs/docker-compose.yaml up
```

### Step 5: Verify Installation

#### Check Running Containers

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
- NameNode: "NameNode RPC up at: namenode/172.x.x.x:9820"
- DataNode: "Successfully sent block report to namenode"
- ResourceManager: "Transitioned to active state"
- NodeManager: "Registered with ResourceManager"

#### Access Web UIs

Open your browser and navigate to:

| Component | URL | Description |
|-----------|-----|-------------|
| **NameNode UI** | http://localhost:9870 | HDFS cluster overview, file browser |
| **DataNode UI** | http://localhost:9864 | DataNode status and blocks |
| **ResourceManager UI** | http://localhost:8088 | YARN applications and cluster resources |
| **NodeManager UI** | http://localhost:8042 | Node-level container management |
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

### Create and Upload Test File

```bash
# Create a test file on local system
echo "Hello Hadoop!" > test.txt
echo "This is a test file for HDFS." >> test.txt
echo "Big Data is awesome!" >> test.txt

# Copy file into NameNode container
docker cp test.txt namenode:/tmp/

# Upload to HDFS
docker exec -it namenode hdfs dfs -put /tmp/test.txt /user/root/test/

# Verify upload
docker exec -it namenode hdfs dfs -ls /user/root/test/

# Read the file from HDFS
docker exec -it namenode hdfs dfs -cat /user/root/test/test.txt
```

### Check HDFS Storage Report

```bash
docker exec -it namenode hdfs dfsadmin -report
```

### Assignment: Uploading a Dataset to HDFS Using Docker

By the end of this assignment, you will be able to:

* Run HDFS in the background
* Download a real-world dataset
* Mount data into a Docker container
* Upload data into HDFS
* Verify that the data exists in HDFS

---

#### Step-by-Step Instructions

##### 1. Make Sure HDFS Is Running

Before starting, ensure that HDFS is already installed and running in the background.

✔️ You should be able to run basic HDFS commands without errors.

---

##### 2. Download the Dataset

Download the dataset from Kaggle:

[https://www.kaggle.com/datasets/asaniczka/1-3m-linkedin-jobs-and-skills-2024](https://www.kaggle.com/datasets/asaniczka/1-3m-linkedin-jobs-and-skills-2024)

After downloading:

* Extract the dataset (if compressed)
* Store it in a local folder on your machine

---

##### 3. Mount the Dataset to a Docker Volume

Configure Docker so the dataset folder on your local machine is mounted into the container.

✔️ This allows the container to read the dataset during ingestion.

---

##### 4. Upload the Dataset to HDFS

From inside the container:

* Upload the mounted dataset into HDFS using HDFS commands
* Choose an appropriate directory path in HDFS (e.g. `/data/linkedin_jobs/`)

---

##### 5. Verify the Upload

Check that the dataset was successfully uploaded by:

* Listing the HDFS directory
* Confirming that the files are visible and readable

---

#### Assignment Submission Format (Screenshots Required 📸)

Submit **screenshots only** (no code files required) that clearly show the following steps:

##### Screenshot 1 — HDFS Running

* Terminal output showing HDFS is running
  *(e.g. HDFS services active or successful HDFS command execution)*

---

##### Screenshot 2 — Dataset Mounted in Docker

* Docker container running
* Proof that the dataset directory is accessible inside the container

---

##### Screenshot 3 — Upload to HDFS

* Terminal output of the command used to upload data into HDFS

---

##### Screenshot 4 — HDFS Verification

* Output of an HDFS `ls` command showing the uploaded dataset

**Happy Learning! 🚀**