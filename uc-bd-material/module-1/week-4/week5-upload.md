## Preparing Data in HDFS for External Tables

When creating **external tables in Hive**, each table should point to a **specific directory in HDFS**. Therefore, it is recommended to create a separate folder for each dataset.

For example:

* `/data/linkedin_jobs/job_postings` → stores `linkedin_job_postings.csv`
* `/data/linkedin_jobs/job_skills` → stores `job_skills.csv`

---

## Step 1: Create the HDFS directories

If the directories do not exist yet, create them using the following commands:

```bash
docker exec -it namenode hdfs dfs -mkdir -p /data/linkedin_jobs/job_postings

docker exec -it namenode hdfs dfs -mkdir -p /data/linkedin_jobs/job_skills
```

---

## Step 2: Verify the directory structure

You can check the folders inside `/data/linkedin_jobs` with:

```bash
docker exec -it namenode hdfs dfs -ls /data/linkedin_jobs/
```

---

## Step 3: Remove unused or incorrectly placed files

If the CSV files were uploaded to the wrong location, remove them first:

```bash
docker exec -it namenode hdfs dfs -rm /data/linkedin_jobs/linkedin_job_postings.csv

docker exec -it namenode hdfs dfs -rm /data/linkedin_jobs/job_skills.csv
```

---

## Step 4: Upload the data to the correct directories

Re-upload each dataset to its corresponding folder:

```bash
docker exec -it namenode hdfs dfs -put ../../data/linkedin-data/linkedin_job_postings.csv /data/linkedin_jobs/job_postings

docker exec -it namenode hdfs dfs -put ../../data/linkedin-data/job_skills.csv /data/linkedin_jobs/job_skills
```

---

## Step 5: Confirm that the files were uploaded successfully

Check that the files exist in their respective directories:

```bash
docker exec -it namenode hdfs dfs -ls /data/linkedin_jobs/job_postings

docker exec -it namenode hdfs dfs -cat /data/linkedin_jobs/job_postings/linkedin_job_postings.csv | head -n 5
```

![](./assets/job-postings-head.png)

```bash
docker exec -it namenode hdfs dfs -ls /data/linkedin_jobs/job_skills

docker exec -it namenode hdfs dfs -cat /data/linkedin_jobs/job_postings/job_skills.csv | head -n 5
```

![](./assets/job-skills-head.png)


After this step, the datasets are ready to be used when creating **Hive external tables**.

