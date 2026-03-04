# 🚀 Quick Setup & Execution Guide

Follow these very simple steps to configure your environment, database, and AWS settings so you can record your project without any issues.

---

## 🛠️ Step 1: Environment Setup
1. Open the project folder (`ETL-pipeline-AWS`) in your terminal.
2. Ensure you have Python installed. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # Activate it (Windows)
   venv\Scripts\activate
   # Activate it (Mac/Linux)
   source venv/bin/activate
   ```
3. Install all required packages:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🐘 Step 2: PostgreSQL Database Setup
1. Open your PostgreSQL tool (e.g., pgAdmin, DBeaver, or command line).
2. Create a new database named `etl_db` (or any name you prefer).
3. Open the `sql/schema.sql` file, copy its contents, and **run the query** inside your new database. This will create the `restaurants` table and necessary indexes.

---

## ☁️ Step 3: AWS S3 Setup
1. Log into your **AWS Management Console**.
2. Go to **S3** and create a new bucket (e.g., `my-etl-pipeline-bucket-2026`). *Remember this name*.
3. Go to **IAM** (Identity and Access Management) -> **Users** -> **Create User**.
   - Create a user (e.g., `etl-user`).
   - Attach policies directly: search for and select `AmazonS3FullAccess` (or create a custom least-privilege policy).
4. After creating the user, click on the user -> **Security credentials** -> **Create access key**.
   - Copy the `Access Key ID` and `Secret Access Key`.

---

## 🔐 Step 4: Configure the `.env` File
1. In the root of your project, rename `.env.example` to exactly `.env`.
2. Open the `.env` file and replace the placeholder values with your real credentials:
   ```env
   # AWS
   AWS_ACCESS_KEY_ID=paste_your_access_key_here
   AWS_SECRET_ACCESS_KEY=paste_your_secret_key_here
   AWS_REGION=us-east-1
   S3_BUCKET_NAME=your_s3_bucket_name

   # Database
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=etl_db
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   ```

---

## 🏃‍♂️ Step 5: Test and Run the Pipeline

Now you are ready to record your task execution!

**1. Execute the full ETL Pipeline:**
Run the main pipeline which will first generate 10,000+ dirty records, then Extract, Clean, Load to AWS S3, and Load to PostgreSQL natively:
```bash
python src/run_pipeline.py
```

**2. Check Your Results:**
- Go to your AWS S3 bucket in the browser. You should see `raw/` and `clean/` folders with your data!
- Go to your PostgreSQL tool and run:
  ```sql
  SELECT * FROM restaurants LIMIT 100;
  ```
  *(You will see all your clean data correctly inserted!)*

**3. (Optional) Run the Dashboard:**
If you want to show off the data interactively during your presentation:
```bash
streamlit run src/app.py
```
