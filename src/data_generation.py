import pandas as pd
import numpy as np
from faker import Faker
import random
import os

# Initialize Faker
fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

NUM_RECORDS = 10000

def generate_dirty_restaurant_data(num_records=NUM_RECORDS):
    """
    Generates a realistic business dataset with 10k+ records.
    Includes dirty data: NaNs, duplicates, inconsistent formats.
    """
    print(f"Generating {num_records} records of dirty restaurant data...")
    
    categories = ['Italian', 'Fast Food', 'Sushi', 'Mexican', 'Indian', 'Vegan', 'Steakhouse', 'Cafe']
    prices = ['$', '$$', '$$$', '$$$$', 'expensive', 'cheap', 'moderate', np.nan] # Inconsistent format
    
    data = []
    
    for i in range(1, num_records + 1):
        # Base realistic data
        res_id = i
        name = fake.company() + (" Restaurant" if random.random() > 0.5 else "")
        category = random.choice(categories)
        price = random.choice(prices)
        
        # Rating logic (Sometimes out of bounds or NaN)
        if random.random() < 0.05:
            rating = np.nan # 5% missing
        elif random.random() < 0.02:
            rating = round(random.uniform(5.1, 10.0), 1) # 2% out of bounds
        else:
            rating = round(random.uniform(1.0, 5.0), 1)
            
        country = fake.country()
        
        # Inconsistent Date Formatting (YYYY-MM-DD vs DD/MM/YYYY vs MM-DD-YYYY)
        date_format_choice = random.choice(['%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y', '%B %d, %Y'])
        created_date = fake.date_between(start_date='-5y', end_date='today').strftime(date_format_choice)
        
        # Inconsistent Casing for Categories and Country
        if random.random() < 0.1:
            category = category.lower()
        if random.random() < 0.1:
            country = country.upper()

        data.append({
            'id': res_id,
            'name': name,
            'category': category,
            'price': price,
            'rating': rating,
            'country': country,
            'created_date': created_date
        })

    df = pd.DataFrame(data)

    # Introduce deliberate duplicates
    num_duplicates = int(num_records * 0.03)
    duplicate_indices = np.random.choice(df.index, num_duplicates, replace=False)
    duplicates_df = df.loc[duplicate_indices].copy()
    
    # Insert duplicates to test ETL deduplication
    df = pd.concat([df, duplicates_df], ignore_index=True)

    # Introduce missing names (2%)
    missing_name_idx = np.random.choice(df.index, int(num_records * 0.02), replace=False)
    df.loc[missing_name_idx, 'name'] = np.nan

    # Shuffle the dataset so duplicates aren't just at the end
    df = df.sample(frac=1).reset_index(drop=True)
    
    # Ensure output directory exists
    os.makedirs('dataset', exist_ok=True)
    output_path = 'dataset/restaurant_data_raw.csv'
    
    df.to_csv(output_path, index=False)
    print(f"Dataset successfully generated with {len(df)} rows and saved to {output_path}")

if __name__ == "__main__":
    generate_dirty_restaurant_data()
