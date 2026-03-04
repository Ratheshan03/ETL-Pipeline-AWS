# Associate Data Engineer ETL Technical Assessment

## Project Overview
This project contains a comprehensive ETL pipeline simulating the extraction, transformation, and loading of business data (restaurants/e-commerce) while integrating AWS S3 and PostgreSQL.

**Project Capabilities:**
- Systematically generates a realistic raw dataset with +10k records, containing missing fields, wrong formats, and duplicates.
- Validates, cleans, and transforms raw data using `pandas`.
- Interacts closely with AWS S3 using `boto3` applying least-privileges.
- Loads structured clean data into a PostgreSQL relational database.
- Provides queries designed to demonstrate optimization and analytical indexing.

## File Structure
- `src/data_generation.py`: Script to generate over 10,000 raw messy records.
- `src/run_pipeline.py`: The main ETL process orchestrating Extraction, Transformation, and DB Loading.
- `src/aws_utils.py`: Contains `boto3` helpers for S3 operations.
- `sql/schema.sql`: Contains the database setup script, primary keys, and indexes. 
- `sql/analytics.sql`: Contains 3 analytical queries testing indexes.
- `.env.example`: Template for environment setups.
- `docs/README.md`: This extensive project guide.

## Prerequisites
- Python 3.9+
- PostgreSQL
- AWS Account (Free Tier) & S3 Bucket

## Setup & Running 
1. **Prepare PostgreSQL Local instance**
   Create a database (default expected name `etl_db`). Run `sql/schema.sql` to apply strictly enforced structures and indexing.

2. **Environment configurations**
   Copy `.env.example` to `.env` and fill in your AWS credentials and PostgreSQL details.

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Full ETL Pipeline**
   Execute this main script. It will generate the 10k+ messy datasets, extract them, clean them, load them into S3 (via Mock), and insert them into PostgreSQL!
   ```bash
   python src/run_pipeline.py
   ```

## S3 Integration Design
Using `boto3` (`src/aws_utils.py`), S3 interacts at two boundaries:
1. **Raw Backup**: Before processing, raw CSV is securely backed up to `s3://bucket-name/raw`.
2. **Processed Output**: After transformation, a clean `restaurant_data_clean.csv` is uploaded to `s3://bucket-name/clean` before proceeding to SQL insertion.
IAM roles should use least privilege policies granting only `s3:PutObject` inside this specific bucket. No secrets are hardcoded; all configuration flows through the python `dotenv` loader.

## Database Optimization & Queries Execution
Our `schema.sql` optimizes the queries inside `analytics.sql`:
1. `idx_restaurants_category`: Enables extreme-speed aggregated counting for Query #1 to reveal category revenues.
2. `idx_restaurants_country`: Greatly aids Query #3 parsing grouped analytics.
3. `idx_restaurants_rating_date`: Accelerates datetime chunking in Query #2.

# Scalability & Future Architecture Thinking
If the system was to grow to ingest **1 Million+ records**, the current Pandas/Memory-bound architecture needs to evolve:

### 1. Processing Scale
- **PySpark/Glue**: Loading 10k rows in memory takes negligible time. For 1+ million rows daily, processing needs distributed computing. We would shift python-pandas to **Apache Spark** using AWS Glue or EMR. 
- **Chunking**: Alternatively, if staying in Python, `pd.read_csv(chunksize=X)` reduces memory overhead continuously batch-processing the S3 bucket chunks.

### 2. Pipeline Scheduling
- **Apache Airflow / AWS MWAA**: We would use Airflow to orchestrate the pipeline DAG instead of a manual script. E.g.
  - Step 1: Wait for S3 event triggers (File landed).
  - Step 2: Spin up Spark job.
  - Step 3: Run data quality rules (Great Expectations).
  - Step 4: Postgres Load. 

### 3. Database Strategy
- **Partitioning**: Creating massive 1M+ tables becomes slow. We would apply PostgreSQL **Declarative Partitioning** on the `created_date` key (`PARTITION BY RANGE (created_date)`).
- **Index Rebalancing**: Heavy insert-pipelines require indexes to be disabled/delayed until post-batch inserts, or we use a Data Warehouse (AWS Redshift / Snowflake) optimized for OLAP column workloads rather than standard Postgres.

### 4. Failure Handling & Idempotency
- Staging Tables: A failed batch insert to DB will result in partial records. Instead, data gets loaded into `staging_restaurants`, checked, then `UPSERT` (Insert ON CONFLICT) into the production table ensuring the pipeline can be safely retried.
- Dead Letter Queues (DLQ): Rejected records (`rejected_records.csv`) currently written locally would be dynamically logged to a monitored S3 DLQ folder feeding alerts to CloudWatch.
