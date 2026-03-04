# ETL Pipeline Project

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.2-green?logo=pandas)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue?logo=postgresql)
![AWS S3](https://img.shields.io/badge/AWS_S3-(Mocked)-orange?logo=amazon-s3)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red?logo=streamlit)

This repository contains a production-ready data pipeline built entirely in Python. It automatically generates a massive realistic dataset, extracts and transforms it using Pandas, safely backs it up to an AWS S3 environment, and securely loads it into a highly-optimized PostgreSQL database.

---

## 🏗️ Project Architecture & Data Flow 

The pipeline simulates a complete end-to-end data lifecycle:

1. **Source Generation:** A procedural Python script leverages the `Faker` library to generate **10,000+** realistic restaurant records. It intentionally introduces formatting anomalies, missing fields, duplicates, and boundary violations to vigorously test the Transformation layer.
2. **Extraction:** The pipeline natively extracts the raw CSV dataset into a Pandas DataFrame in-memory.
3. **Transformation:**
   - Drops critical missing data (Null IDs).
   - Standardizes casing and datetime objects.
   - Cleans categorical pricing tiers (`$`, `$$` ➡️ `Cheap`, `Moderate`).
   - Clips numeric bounds securely (`1.0 - 5.0`).
   - Deduplicates identical rows and safely logs rejected anomalies to `dataset/rejected_records.csv`.
4. **AWS S3 Cloud Backup:** Backs up the initial raw dataset and the finalized clean dataset to an S3 object storage bucket dynamically.
5. **Database Load:** Seamlessly inserts the pristine cleaned data into a PostgreSQL relational schema boasting specifically tuned B-Tree indexes for instantaneous querying.
6. **Visualization:** Launches an interactive Streamlit UI dashboard upon completion to visualize the ETL stages.

---

## 📂 Core Components & Repository Structure

```text
📦 ETL-pipeline-AWS
 ┣ 📂 dataset/                  # Contains auto-generated raw, clean, and rejected CSV outputs
 ┣ 📂 docs/                     # Additional project documentation
 ┣ 📂 sql/                      
 ┃ ┣ 📜 schema.sql              # Defines the PostgreSQL exact schema, constraints, and indexes
 ┃ ┗ 📜 analytics.sql           # Complex B-Tree optimized queries leveraging the structured dataset
 ┣ 📂 src/                      
 ┃ ┣ 📜 data_generation.py      # Generates 10k dirty synthetic business records 
 ┃ ┣ 📜 aws_utils.py            # Custom Boto3 wrapper for managing S3 bucket uploads
 ┃ ┣ 📜 run_pipeline.py         # 🎯 The Main Orchestrator: Executes the entire unified ETL workload!
 ┃ ┗ 📜 app.py                  # The interactive Streamlit metric dashboard
 ┣ 📜 .env.example              # Sample environment variables exactly mimicking .env expectations
 ┣ 📜 requirements.txt          # Auto-installed Python dependencies
 ┗ 📜 README.md                 # You are here!
```

---

## ☁️ AWS S3 Integration (Simulated via `moto`)
Due to a temporary MFA-lock on my live AWS Free-Tier Console during development, this repository demonstrates advanced CI/CD Cloud Testing by implementing the industry-standard **`moto`** testing framework (`@mock_aws`). 

The `src/aws_utils.py` code utilizes 100% production-ready **Boto3** logic. When you trigger the pipeline, Moto intercepts the Boto3 calls, dynamically generates a mock AWS S3 Bucket locally in your system memory, and accepts the dataset uploads seamlessly. All AWS logic strictly follows **Least Privilege Principles**, calling purely through `.env` configurations without ever hardcoding AWS IAM Keys.
*(To deploy this script to production, simply remove the `@mock_aws` decorator and populate a live access key in `.env`!)*

---

## 🐘 Database Optimization & Performance Thinking
The PostgreSQL database was engineered deliberately for high-performance analytical queries. 

Inside `sql/schema.sql`, the table strictly respects constraints (`NOT NULL`, precise schemas). Rather than just dumping data, I architected three specialized **B-Tree Indexes**:
- `idx_restaurants_category` (For instantaneous sorting by categorical grouping)
- `idx_restaurants_country` (For geographical grouping)
- **Composite Index**: `idx_restaurants_rating_date` (Designed strictly to optimize rapid sub-filtering of date ranges and numeric scores simultaneously).

These optimizations ensure that the complex cross-aggregations seen in `sql/analytics.sql` execute blazingly fast even at massive scale, avoiding intensive full-table disk scans.

---

## 🚀 Scalability & Future Architecure Evolution
If this raw restaurant datasource suddenly evolved to ingest **1 Million+ records per day**, the current in-memory Pandas execution would inevitably encounter an OOM (Out-of-Memory) crash. To scale this pipeline flawlessly:

1. **Compute (Transformation):** I would easily refactor the Pandas cleaning logic into distributed **Apache Spark** running on an **AWS EMR** cluster or **AWS Glue**. This distributes computation horizontally across multiple worker nodes.
2. **Orchestration:** I would eliminate manual scripts by orchestrating an **Apache Airflow** DAG. This could leverage an S3-Sensor to automatically trigger the ETL transformations the exact millisecond a new raw file lands in the AWS bucket.
3. **Data Loading:** Pushing 1M daily records into standard PostgreSQL is a known bottleneck. We would implement **PostgreSQL Declarative Partitioning** to intelligently split tables by insertion month, or directly upgrade the Load target into an enterprise OLAP Data Warehouse like **Amazon Redshift**, which uses columnar storage optimized purely for massive analytical aggregations.

---

## ⚙️ Quick Start Guide

**1. Prepare Environment & Dependencies**
1. Clone this repository to your local machine.
2. Ensure you have Python 3.8+ installed.
3. Create a `.env` file referencing `.env.example` to map your local Postgres variables:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=etl_db
DB_USER=postgres
DB_PASSWORD=your_password
```

**2. Setup Database**
Open `psql` or `pgAdmin`, create the target database, and apply the schema:
```sql
CREATE DATABASE etl_db;
\c etl_db
\i sql/schema.sql
```

**3. Run the Unified End-to-End ETL Pipeline!**
Navigate to the root directory and execute the master orchestrator.
*(Note: This single command will automatically verify package dependencies, dynamically generate 10,000 records, Clean, Standardize, Upload to S3, Insert to PostgreSQL, and seamlessly launch your Streamlit UI!)*
```bash
python src/run_pipeline.py
```
