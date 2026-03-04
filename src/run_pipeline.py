import os
import sys
import time
import subprocess

# Ensure dependencies are installed before importing them
def check_dependencies():
    print("Checking system dependencies...")
    try:
        # `-q` runs pip quietly unless it's actively installing new tools
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"])
    except Exception as e:
        print(f"Warning: Could not automatically verify requirements.txt: {e}")

check_dependencies()

import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Import AWS Manager
from aws_utils import AWSManager

# Load environment variables
load_dotenv()

# Mock AWS credentials dynamically
os.environ['AWS_ACCESS_KEY_ID'] = 'mock_access_key'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'mock_secret_key'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

from moto import mock_aws
from data_generation import generate_dirty_restaurant_data

class ETLPipeline:
    def __init__(self):
        self.raw_data_path = 'dataset/restaurant_data_raw.csv'
        self.clean_data_path = 'dataset/restaurant_data_clean.csv'
        self.rejected_data_path = 'dataset/rejected_records.csv'
        self.aws_manager = AWSManager()

    def get_db_connection(self):
        """Creates SQLAlchemy engine for PostgreSQL."""
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "etl_db")
        db_user = os.getenv("DB_USER", "postgres")
        db_pass = os.getenv("DB_PASSWORD", "postgres")
        
        engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}')
        return engine

    def extract(self):
        """Extracts the dataset from CSV file."""
        print("\n\n" + "="*50)
        print("🚀 [1/3] STARTING EXTRACTION PHASE")
        print("="*50)
        time.sleep(1.5)
        
        # Upload Raw Data to S3 First
        self.aws_manager.upload_file_to_s3(self.raw_data_path, "raw/restaurant_data_raw.csv")
        time.sleep(1.0)

        # Load into memory
        if not os.path.exists(self.raw_data_path):
            raise FileNotFoundError(f"Missing raw dataset at {self.raw_data_path}")
        
        df = pd.read_csv(self.raw_data_path)
        print(f"✅ Extracted {len(df)} records from {self.raw_data_path}.\n")
        time.sleep(1.5)
        return df

    def transform(self, df):
        """
        Cleans data and validates constraints.
        """
        print("="*50)
        print("⚙️ [2/3] STARTING TRANSFORMATION PHASE")
        print("="*50)
        time.sleep(1.5)
        
        initial_len = len(df)
        
        # Track rejected items missing critical data
        rejected_df = df[df['name'].isnull()].copy()
        rejected_df['rejected_reason'] = "Missing 'name'"

        # 1. Clean missing values
        df = df.dropna(subset=['name']).copy()
        df['rating'] = df['rating'].fillna(0.0)
        print("- Cleaned missing values and imputed blanks.")
        time.sleep(1.0)
        
        # 2. Standardize Formats (Casing)
        df.loc[:, 'category'] = df['category'].str.title()
        df.loc[:, 'country'] = df['country'].str.title()
        print("- Standardized text casing (Title Cases).")
        time.sleep(1.0)
        
        # 3. Clean Prices
        def clean_price(val):
            if pd.isna(val):
                return 'Moderate'
            val = str(val).lower()
            if val == '$' or val == 'cheap': return 'Cheap'
            elif val == '$$' or val == 'moderate': return 'Moderate'
            elif val == '$$$' or val == '$$$$' or val == 'expensive': return 'Expensive'
            return 'Moderate'
        
        df.loc[:, 'price'] = df['price'].apply(clean_price)
        print("- Standardized price constraints strings (Cheap/Moderate/Expensive).")
        time.sleep(0.5)
        
        # Validate rating bounds
        df.loc[:, 'rating'] = df['rating'].clip(lower=1.0, upper=5.0)
        print("- Validated and clipped rating numeric constraints bounds.")
        time.sleep(0.5)

        # 4. Standardize dates to YYYY-MM-DD
        df['created_date'] = pd.to_datetime(df['created_date'], format='mixed', errors='coerce').dt.date
        df = df.dropna(subset=['created_date'])

        # 5. Remove duplicates
        duplicate_indices = df.duplicated(subset=['id', 'name'], keep='first')
        rejected_duplicates = df[duplicate_indices].copy()
        rejected_duplicates['rejected_reason'] = "Duplicate Entry"
        
        df = df.drop_duplicates(subset=['id', 'name'], keep='first')
        
        # Preserve original ID for Postgres database mapping
        df = df.rename(columns={'id': 'original_id'})
        
        final_len = len(df)
        print(f"\n✅ Transformation complete. Remaining clean records: {final_len}")
        print(f"🗑️ Removed {initial_len - final_len} dirty/duplicate records.")

        # Save Rejected Logs appropriately
        all_rejected_df = pd.concat([rejected_df, rejected_duplicates])
        all_rejected_df.to_csv(self.rejected_data_path, index=False)
        print(f"📝 Logged {len(all_rejected_df)} rejected records locally into {self.rejected_data_path}.\n")
        time.sleep(1.5)
        return df

    def load(self, df):
        """Loads cleaned data into Postgres and AWS."""
        print("="*50)
        print("🐘 [3/3] STARTING LOAD PHASE")
        print("="*50)
        time.sleep(1.5)
        
        # Load local CSV 
        df.to_csv(self.clean_data_path, index=False)
        
        # Uploading Clean Data back to S3
        self.aws_manager.upload_file_to_s3(self.clean_data_path, "clean/restaurant_data_clean.csv")
        
        engine = self.get_db_connection()
        try:
            # Append cleaned data to local Postgres database
            df.to_sql('restaurants', engine, if_exists='append', index=False)
            print("Successfully loaded transformed data into PostgresSQL table 'restaurants'.")
        except Exception as e:
            print(f"Warning: Database insertion failed (Check DB credentials and setup). Error: {e}")
            print(f"Data was secured in S3 and locally.")

    @mock_aws
    def run(self):
        """Orchestrates the ETL execution with Mocked AWS S3."""
        print("Initializing Mock AWS Environment...")
        
        # Create the mock bucket so the upload has a destination
        s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION', 'us-east-1'))
        s3.create_bucket(Bucket=os.getenv('S3_BUCKET_NAME', 'mock-etl-bucket'))
        
        # 1. Generate Dataset first!
        generate_dirty_restaurant_data()
        
        os.makedirs('dataset', exist_ok=True)
        raw_df = self.extract()
        clean_df = self.transform(raw_df)
        self.load(clean_df)
        
        print("\nPipeline Execution Finished! 🚀")
        print("Launching the Streamlit Dashboard automatically...\n")
        
        # Launching the Streamlit application automatically
        subprocess.run([sys.executable, "-m", "streamlit", "run", "src/app.py"])

if __name__ == "__main__":
    import boto3 # Ensure boto3 is available for bucket creation
    pipeline = ETLPipeline()
    pipeline.run()
