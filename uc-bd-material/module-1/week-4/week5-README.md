# Big Data Lab: Querying LinkedIn Jobs Dataset Using Hive + Jupyter

Before starting this tutorial, switch to your personal branch named `week-4/your-name`.

## Run HDFS and Jupyter Services

Execute the following commands to start the Hadoop Distributed File System and Jupyter Notebook services:

```bash 

# Start the namenode and all datanodes
docker compose up -d namenode datanode1 datanode2 datanode3

# Initialize HDFS directories and configurations
docker compose up hdfs-init

```

## Download Required JAR Files

Before running Hive services, you need to download the PostgreSQL JDBC driver. This driver allows Hive to connect to the PostgreSQL metastore database.

**What is a JAR file?**
A JAR (Java ARchive) file is a package that contains compiled Java classes and resources. In this case, the PostgreSQL JDBC driver enables Java applications (like Hive) to communicate with PostgreSQL databases.

**Download command:**

You must be in directory `week-4` to run this command:

```bash
mkdir -p ./hdfs/jars && curl -L -o ./hdfs/jars/postgresql-42.7.9.jar https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.9/postgresql-42.7.9.jar
```

**What this command does:**
- `mkdir -p ./hdfs/jars` - Creates the jars directory if it doesn't exist
- `curl -L -o` - Downloads the file from the Maven repository
- `postgresql-42.7.9.jar` - PostgreSQL JDBC driver version 42.7.9

**Why this is needed:**
- Hive Metastore uses PostgreSQL to store table schemas and metadata
- Without this driver, HiveServer2 cannot connect to the metastore database
- The JAR must be available in Hive's classpath (mounted via Docker volumes)

**Verification:**
After running the command, verify the JAR was downloaded successfully:

```bash
ls -lh ./hdfs/jars/
```

Expected output:
```
-rw-r--r-- 1 user user 1.1M Mar 6 10:00 postgresql-42.7.9.jar
```

## Run Hive Services

Navigate to directory `hdfs/`.

Start the Hive components in the following sequence to ensure proper initialization:

```bash 

# Start PostgreSQL database and Hive Metastore service
docker compose up -d hive-metastore-postgresql hive-metastore

# Start HiveServer2 and Hive CLI tools
docker compose --profile tool up -d hiveserver2 hive-cli

# Restart a specific service if needed (example: HiveServer2)
docker compose --profile tool restart hiveserver2
docker compose --profile tool --build hiveserver2

docker compose up --build jupyter

```

Ensure that all services are up and running. Check the logs for **hdfs-init**, **hiveserver2**, **hive-cli**, and **hive-metastore** to verify their status.

** ⚠️⚠️⚠️ Screenshot the logs for **hdfs-init**, **hiveserver2**, **hive-cli**, and **hive-metastore** to verify their status**

## Troubleshooting
Please refer to this [page](troubleshooting.md)

## Query our Dataset with Apache Hive
- Querying Data with Hive SQL
- Advance Analysis with Apache Spark (via Jupyter)

### Querying Data with Hive SQL (via terminal)

#### **Objective**

Learn how to use Hive's command-line interface (Beeline) to query and analyze LinkedIn jobs data using SQL. This guide shows you how to create tables, run queries, and extract insights from your data.

---

#### **Prerequisites**

Before starting, make sure:
- HiveServer2 is running (`docker ps | grep hiveserver2`)

- **[ 👀 Revision ]** The CSV datasets are stored in HDFS under `/data/linkedin_jobs/`. (If the files listed below are missing in your environment, please follow the instructions in this [document](week5-upload.md).)

  * `/data/linkedin_jobs/linkedin_job_postings` contains `linkedin_job_postings.csv`
  * `/data/linkedin_jobs/job_skills` contains `job_skills.csv`

- Hive metastore is healthy (`docker ps | grep metastore`)

---

#### **Part 1: Connecting to Hive**

##### **Step 1: Connect to Hive via Beeline**

You have two options to connect:

#### **Option A: From Your Terminal (Recommended)**

Open your terminal and run:

```bash
docker exec -it hive-cli beeline -u jdbc:hive2://hiveserver2:10000 -n hive
```

**Expected Output:**
```
Connecting to jdbc:hive2://hiveserver2:10000
Connected to: Apache Hive (version 4.0.0)
Driver: Hive JDBC (version 4.0.0)
Transaction isolation: TRANSACTION_REPEATABLE_READ
Beeline version 4.0.0 by Apache Hive
0: jdbc:hive2://hiveserver2:10000>
```

#### **Option B: Via Docker Desktop**

1. Open **Docker Desktop**
2. Find the `hive-cli` container
3. Click on it and go to the **Exec** tab
4. Run these commands:

```bash
beeline
```

Then connect:

```sql
!connect jdbc:hive2://localhost:10000
```

When prompted:
- **Username:** `hive` (or just press Enter)
- **Password:** (just press Enter - no password needed)

**Tip:** The prompt `0: jdbc:hive2://hiveserver2:10000>` means you're connected successfully!


** ⚠️⚠️⚠️ Screenshot the logs for to verify that you're connected (either option A or B)**

---

#### **Part 2: Setting Up Your Database and Tables**

##### **Step 2: Create a Database**

**What this does:** Creates a database (like a folder) to organize your tables.

**Copy and paste this:**

```sql
CREATE DATABASE linkedin;
USE linkedin;
```


**Expected Output:**
```
No rows affected (0.156 seconds)
No rows affected (0.023 seconds)
```

**Note:** The `USE linkedin;` command switches to your new database. All tables you create will be stored here.

---

##### **Step 3: Create Table for Job Postings**

**What this does:** Tells Hive how to read the `linkedin_job_postings.csv` file.

**Copy and paste this:**

**[ 👀 Revision ]**

```sql

DROP TABLE job_postings;


CREATE EXTERNAL TABLE job_postings_raw (
  job_link STRING,
  last_processed_time TIMESTAMP,
  got_summary BOOLEAN,
  got_ner BOOLEAN,
  is_being_worked BOOLEAN,
  job_title STRING,
  company STRING,
  job_location STRING,
  first_seen DATE,
  search_city STRING,
  search_country STRING,
  search_position STRING,
  job_level STRING,
  job_type STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/linkedin_jobs/job_postings'
TBLPROPERTIES ('skip.header.line.count'='1');
```


**Expected Output:**
```
No rows affected (0.234 seconds)
```
** ⚠️⚠️⚠️ Screenshot **


**Understanding the Code:**

| Line | What It Means |
|------|---------------|
| `CREATE EXTERNAL TABLE` | Create a table without moving the data |
| `job_id STRING, title STRING...` | Define column names and types |
| `FIELDS TERMINATED BY ','` | This is a CSV file (comma-separated) |
| `LOCATION '/data/linkedin_jobs/'` | Where the CSV files are in HDFS |
| `'skip.header.line.count'='1'` | Skip the first row (header) |

---

##### **Step 4: Create Table for Skills**

**What this does:** Creates a table for the `job_skills.csv` file.

**Copy and paste this:**

**[ 👀 Revision ]**

```sql

DROP TABLE job_skills;

CREATE EXTERNAL TABLE job_skills_raw (
  job_link STRING,
  job_skills STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/linkedin_jobs/job_skills/'
TBLPROPERTIES ('skip.header.line.count'='1');
```

**Expected Output:**
```
No rows affected (0.198 seconds)
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Step 5: Verify Your Tables**

**What this does:** Checks that your tables were created successfully.

**Copy and paste each command:**

```sql
-- Show all tables in the current database
SHOW TABLES;
```
** ⚠️⚠️⚠️ Screenshot **

**Expected Output:**

***The list of tables returned may vary depending on the dataset you are using.***

```
+---------------------+
| tab_name            |
+---------------------+
| job_skills_raw      |
| job_postings_raw    |
+---------------------+
2 rows selected (0.089 seconds)
```

** ⚠️⚠️⚠️ Screenshot **

---

**Check the structure of the jobs table:**

```sql
DESCRIBE job_postings_raw;
```

**Expected Output:**
```
+----------------------+------------+----------+
|      col_name        | data_type  | comment  |
+----------------------+------------+----------+
| job_link             | string     |          |
| last_processed_time  | timestamp  |          |
| got_summary          | boolean    |          |
| got_ner              | boolean    |          |
| is_being_worked      | boolean    |          |
| job_title            | string     |          |
| company              | string     |          |
| job_location         | string     |          |
| first_seen           | date       |          |
| search_city          | string     |          |
| search_country       | string     |          |
| search_position      | string     |          |
| job_level            | string     |          |
| job_type             | string     |          |
+----------------------+------------+----------+
```

** ⚠️⚠️⚠️ Screenshot **

---

**Count how many jobs and skills you have:**

```sql
SELECT COUNT(*) FROM job_postings_raw;
```

**Expected Output:**
```
+---------+
| _c0     |
+---------+
| 1348511 |
+---------+
1 row selected (1.234 seconds)
```

** ⚠️⚠️⚠️ Screenshot **


```sql
SELECT COUNT(*) FROM job_skills_raw;
```

**Expected Output:**
```
+---------+
| _c0     |
+---------+
| 1296381 |
+---------+
1 row selected (0.987 seconds)
```

** ⚠️⚠️⚠️ Screenshot **


**Checkpoint:** If you see row counts for both tables, you're ready to proceed!

**[ 👀 Revision ]**

### Data Cleaning

When running [Queries joining `job_postings` and `job_skills`](#queries-joining-job_postings-and-job_skills) , an error occurs because the query uses:

```sql
LATERAL VIEW explode(split(job_skills, ',')) e AS skill
```

This operation may attempt to **explode an empty string**, which leads to issues during execution.

This raises two possible questions:

* Is there **no relationship** between the `job_postings` and `job_skills` tables?
* Or does the relationship exist, but the **data is not properly cleaned**, preventing the values from matching correctly?

After inspection, the issue is caused by **data quality problems** rather than missing relationships.

Two main cleaning steps are required:

1. **Remove the header row**, since it was not skipped when loading the CSV files.
2. **Standardize the `job_link` format** so that the values match between the two tables. In this case, the `job_link` values in `job_skills` need to include double quotes.

To solve this, we create **clean view tables** based on the raw external tables.

---

### Clean View for `job_postings`

```sql
CREATE VIEW job_postings AS
SELECT *
FROM job_postings_raw
WHERE job_link <> 'job_link';
```

This view removes the header row that was incorrectly read as data.

---

### Clean View for `job_skills`

```sql
CREATE VIEW job_skills AS
SELECT
  concat('"', job_link, '"') AS job_link,
  job_skills
FROM job_skills_raw
WHERE job_link <> 'job_link';
```

This view performs two cleaning steps:

* Removes the header row.
* Adds double quotes to the `job_link` values so they match the format used in the `job_postings` table.

After creating these cleaned views, queries involving **joins or skill extraction** should work correctly. Now, let's check how many rows are successfully joined, using this query:

```bash
SELECT COUNT(*) AS matched_rows
FROM job_postings p
JOIN job_skills s
ON p.job_link = s.job_link;
```

The result is greater than 0, meaning that the tables are correctly related.


```bash
+---------------+
| matched_rows  |
+---------------+
| 1296381       |
+---------------+
```

---

#### **Part 3: Basic Queries**

##### **Step 6: Your First Query!**

**What this does:** Shows sample job postings.

**Copy and paste this:**

```sql
SELECT * FROM job_postings LIMIT 10;
```

**Tip:** The `LIMIT 10` shows only 10 rows. Remove it to see all rows (but this takes longer!).

** ⚠️⚠️⚠️ Screenshot **
---

#### **Part 4: Answering Real Questions**

##### Queries on `job_skills`

##### **Question 1: What are the newest job postings?**

**Copy and paste this:**

```sql
SELECT job_title, company, job_location, first_seen
FROM job_postings
ORDER BY first_seen DESC
LIMIT 10;
```

**What you're learning:**

* Sorting by date with `ORDER BY`
* Sampling with `LIMIT`


** ⚠️⚠️⚠️ Screenshot **
---

##### **Question 2: Which companies are hiring the most?**

**Copy and paste this:**

```sql
SELECT company, COUNT(*) AS job_count
FROM job_postings
GROUP BY company
ORDER BY job_count DESC
LIMIT 10;
```

**What you're learning:**

* Aggregation with `COUNT(*)`
* `GROUP BY` patterns


** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 3: Which locations have the most job postings?**

**Copy and paste this:**

```sql
SELECT job_location, COUNT(*) AS job_count
FROM job_postings
GROUP BY job_location
ORDER BY job_count DESC
LIMIT 10;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 4: What job types are most common?**

**Copy and paste this:**

```sql
SELECT job_type, COUNT(*) AS total_jobs
FROM job_postings
GROUP BY job_type
ORDER BY total_jobs DESC;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 5: What job levels show up most often?**

**Copy and paste this:**

```sql
SELECT job_level, COUNT(*) AS total_jobs
FROM job_postings
GROUP BY job_level
ORDER BY total_jobs DESC;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### Queries on `job_skills`

**Schema fields:**
`job_link, job_skills`

> If `job_skills` is a comma-separated string, use `split(...)`.
> If it’s an `array<string>`, remove `split(...)` and just `explode(job_skills)`.

##### **Question 1: What skills appear most frequently?**

**Copy and paste this:**

```sql
SELECT
  trim(skill) AS skill,
  COUNT(*) AS times_requested
FROM job_skills
LATERAL VIEW explode(split(job_skills, ',')) e AS skill
GROUP BY trim(skill)
ORDER BY times_requested DESC
LIMIT 15;
```

** ⚠️⚠️⚠️ Screenshot **
---

##### **Question 2: How many skills are listed per job posting?**

**Copy and paste this:**

```sql
SELECT
  job_link,
  size(split(job_skills, ',')) AS skill_count
FROM job_skills
ORDER BY skill_count DESC
LIMIT 10;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 3: Which job postings mention Python?**

**Copy and paste this:**

```sql
SELECT job_link, job_skills
FROM job_skills
WHERE lower(job_skills) LIKE '%python%'
LIMIT 10;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 4: Which skills appear in at least 50 postings?**

**Copy and paste this:**

```sql
SELECT
  trim(skill) AS skill,
  COUNT(*) AS job_count
FROM job_skills
LATERAL VIEW explode(split(job_skills, ',')) e AS skill
GROUP BY trim(skill)
HAVING COUNT(*) >= 50
ORDER BY job_count DESC;
```


** ⚠️⚠️⚠️ Screenshot **

---

### Queries joining `job_postings` and `job_skills`


#### **Part 5: Advanced Queries with JOINs**

**Join key:** `job_link`

##### **Question 1: Top skills for a specific city**

**Copy and paste this:**

**[ 👀 Revision ]**

```sql
SELECT
  trim(skill) AS skill,
  COUNT(*) AS times_requested
FROM (
  SELECT
    j.job_type,
    s.job_skills
  FROM job_postings j
  JOIN job_skills s
    ON j.job_link = s.job_link
  WHERE lower(j.search_city) LIKE '%london%'
) t
LATERAL VIEW explode(split(t.job_skills, ',')) e AS skill
GROUP BY trim(skill)
ORDER BY times_requested DESC
LIMIT 15;
```

**What you're learning:**

* `JOIN` on a shared key
* Filtering on one table while aggregating from the other

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 2: Top skills by job type**

**Copy and paste this:**

**[ 👀 Revision ]**

```sql
SELECT
  t.job_type,
  trim(skill) AS skill,
  COUNT(*) AS cnt
FROM (
  SELECT
    j.job_type,
    s.job_skills
  FROM job_postings j
  JOIN job_skills s
    ON j.job_link = s.job_link
) t
LATERAL VIEW explode(split(t.job_skills, ',')) e AS skill
GROUP BY t.job_type, trim(skill)
ORDER BY cnt DESC
LIMIT 15;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 3: Which companies mention “Kubernetes” the most?**

**Copy and paste this:**

**[ 👀 Revision ]**

```sql
SELECT
  j.company,
  COUNT(*) AS postings_mentioning_kubernetes
FROM job_postings j
JOIN job_skills s
  ON j.job_link = s.job_link
WHERE lower(s.job_skills) LIKE '%kubernetes%'
GROUP BY j.company
ORDER BY postings_mentioning_kubernetes DESC
LIMIT 15;
```

** ⚠️⚠️⚠️ Screenshot **

---

##### **Question 4: Skills in Senior roles (most common)**

**Copy and paste this:**

**[ 👀 Revision ]**

```sql
SELECT
  trim(skill) AS skill,
  COUNT(*) AS cnt
FROM (
  SELECT
    j.job_level,
    s.job_skills
  FROM job_postings j
  JOIN job_skills s
    ON j.job_link = s.job_link
  WHERE lower(j.job_level) LIKE '%senior%'
) t
LATERAL VIEW explode(split(t.job_skills, ',')) e AS skill
GROUP BY trim(skill)
ORDER BY cnt DESC
LIMIT 15;
```


** ⚠️⚠️⚠️ Screenshot **

---

#### **Useful Beeline Commands**

While in Beeline, you can use these commands:

| Command | What It Does |
|---------|--------------|
| `!quit` or `!exit` | Exit Beeline |
| `!help` | Show all available commands |
| `!tables` | List all tables (same as SHOW TABLES) |
| `!describe tablename` | Show table structure |
| `!set` | Show all Hive settings |
| `!sh ls` | Run shell commands |

**Example:**
```sql
-- List all tables
!tables

-- Exit Beeline
!quit
```

**To exit Beeline, type:**
```sql
!quit
```

### Advance Analysis with Apache Spark (via Jupyter)

#### **Objective**

Learn how to access Hive tables from Jupyter Notebook using PySpark instead of reading CSV files directly. This approach is faster and more efficient for big data analysis.

---

#### **Prerequisites**

Before starting, make sure:
- Hive tables are created (`jobs`, `skills` tables in `linkedin` database)
- HiveServer2 is running (`docker ps | grep hiveserver2`)
- Jupyter is running (http://localhost:8888)
- Metastore is running (`docker ps | grep metastore`)

---

#### **Step-by-Step Instructions**

Open Jupyter Notebook and create a **new Python notebook**. Follow these steps:

---

##### **Cell 1: Import Libraries and Create Spark Session**

**What this does:** Sets up PySpark with Hive support so we can read tables from Hive.

**Copy this code:**

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
import matplotlib.pyplot as plt
import pandas as pd

# Create Spark session with Hive support
spark = SparkSession.builder \
    .appName("LinkedIn Jobs Analysis") \
    .config("spark.sql.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse") \
    .config("hive.metastore.uris", "thrift://hive-metastore:9083") \
    .enableHiveSupport() \
    .getOrCreate()

print("Spark session created successfully!")
print(f"Spark version: {spark.version}")
```

**Expected Output:**
```
Spark session created successfully!
Spark version: 3.x.x
```

**💡 Explanation:**
- `.enableHiveSupport()` - Allows Spark to connect to Hive
- `hive.metastore.uris` - Points to the Hive metastore service
- This only needs to be run once per notebook

---

##### **Cell 2: Explore Available Databases**

**What this does:** Lists all databases in Hive to confirm connection.

**Copy this code:**

```python
# Show all databases
print("Available databases:")
spark.sql("SHOW DATABASES").show()
```

**Expected Output:**
```
Available databases:
+-----------+
|  database |
+-----------+
|   default |
|  linkedin |
+-----------+
```

**Note:** You should see your `linkedin` database listed. If not, you need to create it first in Hive.

---

##### **Cell 3: Switch to Your Database and List Tables**

**What this does:** Selects the `linkedin` database and shows all tables.

**Copy this code:**

```python
# Use the linkedin database
spark.sql("USE linkedin")
print("Using database: linkedin")

# Show all tables in this database
print("\nAvailable tables:")
spark.sql("SHOW TABLES").show()
```

**Expected Output:**
```
Using database: linkedin

Available tables:
+---------+----------------+-----------+
|namespace|       tableName|isTemporary|
+---------+----------------+-----------+
| linkedin|  job_skills_raw|      false|
| linkedin|job_postings_raw|      false|
| linkedin|      job_skills|      false|
| linkedin|    job_postings|      false|
+---------+----------------+-----------+
```

---

##### **Cell 4: Check Table Schema (Optional)**

**What this does:** Shows the structure of your tables to verify column names and types.

**Copy this code:**

```python
# See the structure of the jobs table
print("Jobs table schema:")
spark.sql("DESCRIBE job_postings").show(truncate=False)

print("\nSkills table schema:")
spark.sql("DESCRIBE job_skills").show(truncate=False)
```

**Expected Output:**
```
Jobs table schema:
+------------+---------+-------+
|    col_name|data_type|comment|
+------------+---------+-------+
|      job_id|   string|   null|
|       title|   string|   null|
|     company|   string|   null|
|    location|   string|   null|
| posted_date|   string|   null|
|  salary_min|   double|   null|
|  salary_max|   double|   null|
|    job_type|   string|   null|
+------------+---------+-------+
```

**💡 Tip:** Use this to verify your column names match the analysis code!

---

##### **Cell 5: Load Tables into DataFrames**

**What this does:** Loads Hive tables into Spark DataFrames for analysis.

**Copy this code:**

```python
# Load tables from Hive
jobs = spark.table("job_postings")
skills = spark.table("job_skills")

# Count rows
print(f"Loaded {jobs.count()} jobs")
print(f"Loaded {skills.count()} skills")

# Show first 5 rows
print("\nSample job postings:")
jobs.show(5, truncate=False)
```
**🎯 Key Point:** Notice we use `spark.table("job_postings")` instead of `spark.read.csv(...)`. This is faster!

---

##### **Cell 6: Find Most In-Demand Skills**

**What this does:** Analyzes which skills appear most frequently in job postings.

**Copy this code:**

```python
# Count how many times each skill appears
skill_demand = skills \
    .groupBy('job_skills') \
    .agg(count('*').alias('demand')) \
    .orderBy(col('demand').desc())

print("Top 20 Most In-Demand Skills:")
skill_demand.show(20, truncate=False)
```

**📊 What you're learning:** How to use `.groupBy()` and `.agg()` for aggregation analysis.

---

##### **Cell 7: Top Locations by Job Volume (and Latest Posting Date)**

**What this does:** Finds which locations have the most job postings, and shows the most recent posting date in each location.

**Copy this code:**

```python
from pyspark.sql.functions import col, count, max as max_, to_date

# jobs DataFrame is job_postings
jobs = spark.table("job_postings")

# Group by location
location_activity = jobs \
    .groupBy("job_location") \
    .agg(
        count("*").alias("job_count")
    ) \
    .orderBy(col("job_count").desc())

print("Top 10 Locations by Job Count:")
location_activity.show(10, truncate=False)
```

**What you're learning:**

* `groupBy()` + `count()` for frequency

##### **Cell 8: Join Tables — Most In-Demand Skills (Overall)**

**What this does:** Joins `job_postings` with `job_skills` and ranks the most common skills.

> Assumes `job_skills.job_skills` is a comma-separated string.
> If it’s an array, replace `split(..., ',')` with just `col('job_skills')`.

**Copy this code:**

```python
from pyspark.sql.functions import explode, split, trim

jobs = spark.table("job_postings")
skills = spark.table("job_skills")

# Join on job_link
jobs_skills = jobs.join(skills, on="job_link", how="inner")

# Explode comma-separated skill string into one row per skill
skills_exploded = jobs_skills \
    .withColumn("skill", explode(split(col("job_skills"), ","))) \
    .withColumn("skill", trim(col("skill")))

skill_demand = skills_exploded \
    .groupBy("skill") \
    .agg(count("*").alias("times_requested")) \
    .orderBy(col("times_requested").desc())

print("Top 15 Most In-Demand Skills:")
skill_demand.show(15, truncate=False)
```
**Key concept:** This demonstrates a **JOIN** on `job_link` + transforming nested skill lists into rows.

---

##### **Cell 9: Visualize Top Skills (Demand Bar Chart)**

**What this does:** Creates a bar chart of the most in-demand skills.

**Copy this code:**

```python
import matplotlib.pyplot as plt

# Convert top 15 skills to Pandas for plotting
skill_df = skill_demand.limit(15).toPandas()

plt.figure(figsize=(12, 6))
plt.barh(skill_df["skill"][::-1], skill_df["times_requested"][::-1])
plt.xlabel("Number of Job Postings Mentioning Skill", fontsize=12)
plt.ylabel("Skill", fontsize=12)
plt.title("Top 15 Most In-Demand Skills", fontsize=14)
plt.tight_layout()
plt.show()
```

**Expected Output:**

* A horizontal bar chart of skills ranked by demand.

---

##### **Cell 10: Visualize Top Locations by Job Count**

**What this does:** Creates a bar chart comparing number of postings per location.

**Copy this code:**

```python
# Convert top 10 locations to Pandas
location_df = location_activity.limit(10).toPandas()

plt.figure(figsize=(12, 6))
plt.bar(location_df["job_location"], location_df["job_count"])
plt.xlabel("Location", fontsize=12)
plt.ylabel("Number of Job Postings", fontsize=12)
plt.title("Top 10 Locations by Job Count", fontsize=14)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()
```

**Expected Output:**

* Bar chart showing top locations by job count.

##### **Cell 11: Close Spark Session (Optional)**

**What this does:** Properly shuts down Spark when you're done.

**Copy this code:**

```python
# Stop the Spark session
spark.stop()
print("Spark session closed")
```

**Note:** Only run this when you're completely done with analysis. You'll need to restart from Cell 1 if you want to do more work.


** ⚠️⚠️⚠️ Screenshot is not needed, but push this jupyter file to your branch: `week-4/your-name` **


---

#### **Comparison: CSV vs Hive Tables**

##### **Old Way (Reading CSV):**
```python
jobs = spark.read.csv(
    "hdfs://namenode:9000/data/linkedin_jobs/linkedin_job_postings.csv",
    header=True,
    inferSchema=True
)
```

**Problems:**
- ❌ Slower (reads entire file)
- ❌ Must infer schema every time
- ❌ No metadata
- ❌ Can't use SQL easily

##### **New Way (Reading Hive Tables):**
```python
spark = SparkSession.builder.enableHiveSupport().getOrCreate()
spark.sql("USE linkedin")
jobs = spark.table("job_postings")
```

**Benefits:**
- Faster (uses metadata)
- Schema already defined
- Can use SQL queries
- Supports partitioning