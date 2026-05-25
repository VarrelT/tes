# End-of-Semester Project Guide — Big Data Processing

**Course:** Big Data Processing  

**Level:** Undergraduate (3rd Year)  


**Submission:** Pull Request on branch `project/bdp-class__your-group-name` (i.e: `project/class-a__power-rangers-group`)


**Weeks:** 14 to 15



**Submission Date:** Week-16 

- **Class A: 9th June 2026**
- **Class B: 12th June 2026**


---

## Overview

This project is completed in groups of 5 students.

The final project asks you to design and build a **working big data pipeline** from scratch using the tools covered this semester: distributed storage, batch processing, stream ingestion, stream processing, and live visualization. You choose your own dataset, domain, and problem statement.

The system must run on any laptop using Docker Compose. A grader should be able to clone your repository, follow your README, and see the full pipeline running. **If a grader can reproduce your project from scratch by following your README alone, your project gets 40 points.**

---

## What You Decide

You are free to choose:

- **Dataset** — any publicly available dataset relevant to your domain (see recommendations at the end of this document)
- **Domain** — e-commerce, logistics, finance, IoT, social media, food delivery, or any other area with a clear business question
- **Problem statement** — what question does your pipeline answer? define at least one batch insight and one real-time metric
- **Aggregations**

---

## Deliverables

Submit a pull request on branch `project/bdp-class__your-group-name`. The structure below is an **example**:

```
project/
├── docker-compose.yml          # starts the full stack
├── README.md                   # see requirements below
├── producer/
│   ├── producer.py
│   └── requirements.txt
├── jobs/
│   ├── batch_analysis.py
│   └── streaming_job.py
├── dashboard/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
└── data/
    └── sample_data.csv         # or a documented download script
```

### README Requirements

The README is a major part of your grade. It must read like a **technical report** — someone who has never seen your project should be able to understand what you built, why, and how to run it. Structure it in the following order:

1. **Architecture Diagram** — image placed at the top; show every component and the direction data flows between them

2. **Project Description** — what domain did you choose, what system did you build, and what does it do end-to-end

3. **Problem Statement** — what specific business questions does this pipeline answer? for example: 
- one batch insight (e.g., _"which product category had the most views in the last 6 months?"_) 
- one real-time metric (e.g., _"how many checkout events are arriving per minute right now?"_)
depends on the dataset

4. **Dataset** — what dataset you used, where it comes from, its size, and the key fields your pipeline relies on

5. **How to Run** — exact step-by-step commands, i.e: `git clone` → `docker compose up` → start producer → submit Spark jobs → open dashboard

6. **Expected Output** — describe or screenshot what the Spark console prints and what the Streamlit dashboard looks like when everything is working

7. **Findings & Conclusion** — what did you learn from the batch analysis? what patterns appear in the live stream? connect the data back to your problem statement

8. **Known Limitations** — what does not work, what corners were cut, and what you would improve given more time

---

## Recommended Public Datasets

All datasets below are freely downloadable (Kaggle requires a free account). The **Size** column is the approximate raw file size. These are suggestions — you may use any publicly available dataset that fits your chosen domain and problem statement.

> **Kaggle CLI download:**
Example: 

> ```bash
> pip install kaggle
> kaggle datasets download -d <owner>/<dataset-slug> --unzip
> ```

---

### E-commerce & Clickstream

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **eCommerce behavior data (multi-category store)** | ~900 MB | ~285 M events | `event_time`, `event_type` (view/cart/purchase), `product_id`, `category_code`, `user_id`, `price` | [Kaggle](https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store) |
| **Retailrocket Recommender Dataset** | ~130 MB | ~2.76 M events | `timestamp`, `visitorid`, `event` (view/addtocart/transaction), `itemid` | [Kaggle](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset) |
| **Clickstream Data for Online Shopping** | ~10 MB | ~165 K sessions | `session_id`, `page_1_main_category`, `page_2_clothing_model`, `order` | [Kaggle](https://www.kaggle.com/datasets/tunguz/clickstream-data-for-online-shopping) |

---

### Ride-hailing & Logistics

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **NYC TLC Yellow Taxi Trip Records (2024)** | ~2 GB / month | ~60 M / year | `tpep_pickup_datetime`, `tpep_dropoff_datetime`, `PULocationID`, `DOLocationID`, `trip_distance`, `fare_amount` | [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) |
| **NYC TLC on AWS Open Data** | Parquet, ~50 GB total | 1.5 B (all years) | same as above | [AWS Registry](https://registry.opendata.aws/nyc-tlc-trip-records-pds/) |

> Since May 2022 the TLC publishes data as Parquet, not CSV. Spark reads Parquet natively with `spark.read.parquet(...)`. No account needed — direct HTTP download:
> ```bash
> curl -O https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet
> ```

---

### NLP & Sentiment Analysis

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **Amazon Customer Reviews 2023 (per-category subsets)** | ~100–500 MB per category | 142 M total | `text`, `rating`, `asin`, `timestamp`, `verified_purchase` | [Hugging Face](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) |
| **Amazon Customer Reviews (AWS S3)** | ~50 GB full | 130 M+ | `product_title`, `star_rating`, `review_body`, `review_date`, `product_category` | [AWS S3](https://s3.amazonaws.com/amazon-reviews-pds/readme.html) |
| **News Sentiment Dataset** | ~50 MB | ~200 K articles | `headline`, `category`, `sentiment_score`, `date` | [Kaggle](https://www.kaggle.com/datasets/hoshi7/news-sentiment-dataset) |

> Download a single Amazon category (e.g., Electronics ~500 MB):
> ```bash
> pip install datasets
> python -c "from datasets import load_dataset; ds = load_dataset('McAuley-Lab/Amazon-Reviews-2023', 'raw_review_Electronics', split='full'); ds.to_csv('amazon_electronics.csv')"
> ```

---

### IoT & Sensor Monitoring

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **Temperature Readings: IoT Devices** | ~10 MB | ~600 K readings | `noted_date`, `temp`, `out/in` (indoor/outdoor), `device_id` | [Kaggle](https://www.kaggle.com/datasets/atulanandjha/temperature-readings-iot-devices) |
| **IoT-based Energy & Environmental Parameters (2024)** | ~200 MB | multi-sensor, 6 months | `timestamp`, `temperature`, `humidity`, `energy_consumption`, `occupancy` | [ScienceDirect](https://www.sciencedirect.com/article/pii/S2352340924007352) |

---

### Stock / Financial Data

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **Stock Market Dataset (Nasdaq stocks & ETFs)** | ~900 MB | Decades of daily OHLCV | `Date`, `Open`, `High`, `Low`, `Close`, `Volume`, `ticker` | [Kaggle](https://www.kaggle.com/datasets/jacksoncrow/stock-market-dataset) |
| **Massive Yahoo Finance Dataset (Top 500)** | ~500 MB | Multi-year daily | `Date`, `Open`, `High`, `Low`, `Close`, `Adj Close`, `Volume`, `ticker` | [Kaggle](https://www.kaggle.com/datasets/iveeaten3223times/massive-yahoo-finance-dataset) |
| **US Stock Market Historical OHLCV** | ~50 MB | 184 K rows | `date`, `open`, `high`, `low`, `close`, `volume`, `sector`, `company` | [Kaggle](https://www.kaggle.com/datasets/asadullahcreative/us-stock-market-historical-ohlcv-dataset) |

---

### Food Delivery

| Dataset | Size | Rows | Key Fields | Link |
|---------|------|------|------------|------|
| **Zomato Delivery Operations Analytics** | ~15 MB | ~45 K orders | `Order_Date`, `Cuisine_Type`, `Order_Status`, `Delivery_Time_mins`, `Customer_Rating`, `Restaurant_Name`, `City` | [Kaggle](https://www.kaggle.com/datasets/saurabhbadole/zomato-delivery-operations-analytics-dataset) |
| **Food Delivery Dataset** | ~5 MB | ~10 K rows | `order_id`, `restaurant_id`, `delivery_time`, `order_value`, `city` | [Kaggle](https://www.kaggle.com/datasets/harshadmane/delivery-dataset) |