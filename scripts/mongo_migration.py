import os
import re
import time
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
from pymongo import MongoClient, ReplaceOne

BASE = Path(__file__).resolve().parent.parent
CSV_FILE = BASE / 'data' / 'flipkart_310_mix_with_ids.csv'

def load_dotenv():
    env_path = BASE / '.env'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, val = line.split('=', 1)
                    key = key.strip()
                    if key not in os.environ:
                        os.environ[key] = val.strip()

# Load env variables
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "smart_warehouse")

TYPE_CATEGORY_MAP = {
    'laptop': 1,
    'phone': 2,
    'watch': 3,
}

CASE_ROWS = [
    {'case_id': 'A1', 'row_letter': 'A', 'column_num': 1, 'is_occupied': True},
    {'case_id': 'A2', 'row_letter': 'A', 'column_num': 2, 'is_occupied': True},
    {'case_id': 'A3', 'row_letter': 'A', 'column_num': 3, 'is_occupied': True},
    {'case_id': 'B1', 'row_letter': 'B', 'column_num': 1, 'is_occupied': True},
    {'case_id': 'B2', 'row_letter': 'B', 'column_num': 2, 'is_occupied': True},
    {'case_id': 'B3', 'row_letter': 'B', 'column_num': 3, 'is_occupied': True},
    {'case_id': 'C1', 'row_letter': 'C', 'column_num': 1, 'is_occupied': True},
    {'case_id': 'C2', 'row_letter': 'C', 'column_num': 2, 'is_occupied': True},
    {'case_id': 'C3', 'row_letter': 'C', 'column_num': 3, 'is_occupied': True},
]

def clean_details(details_str):
    if not isinstance(details_str, str) or pd.isna(details_str):
        return []
    # Extract strings wrapped in single quotes
    items = re.findall(r"'(.*?)'", details_str)
    if not items:
        # Fallback if no single quotes, clean brackets and split
        clean_str = details_str.replace('[', '').replace(']', '').strip()
        items = [i.strip().strip("'\"") for i in clean_str.split('\n') if i.strip()]
    return items

def migrate():
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {CSV_FILE}")

    print(f"Connecting to MongoDB at {MONGODB_URI}...")
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
    db = client[DB_NAME]
    
    # Wait for MongoDB to be ready with a retry loop
    max_retries = 15
    for i in range(max_retries):
        try:
            client.admin.command('ping')
            print("Successfully connected to MongoDB!")
            break
        except Exception as e:
            if i == max_retries - 1:
                print("Could not connect to MongoDB. Exiting.")
                raise e
            print(f"Waiting for MongoDB to be ready... (attempt {i+1}/{max_retries})")
            time.sleep(2)

    # Read CSV
    df = pd.read_csv(CSV_FILE, encoding='utf-8')
    if 'product_id' not in df.columns or 'case_id' not in df.columns:
        raise ValueError('CSV must contain product_id and case_id columns')

    # Convert dataframe values
    df['selling_price'] = pd.to_numeric(df['Selling Price'], errors='coerce')
    df['mrp'] = pd.to_numeric(df['MRP'], errors='coerce')
    df['ratings'] = pd.to_numeric(df['Ratings'], errors='coerce')
    df['num_ratings'] = pd.to_numeric(df['num_ratings'], errors='coerce')
    df['num_reviews'] = pd.to_numeric(df['num_reviews'], errors='coerce')
    df['category_id'] = df['type'].map(TYPE_CATEGORY_MAP)

    products = []
    assignments = []
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')

    for _, row in df.iterrows():
        p_id = row['product_id']
        c_id = row['case_id']
        
        details = clean_details(row.get('Details'))

        product_doc = {
            'product_id': p_id,
            'name': row['Name'],
            'brand': row.get('Brand') if pd.notna(row.get('Brand')) else None,
            'selling_price': int(row['selling_price']) if pd.notna(row['selling_price']) else None,
            'mrp': int(row['mrp']) if pd.notna(row['mrp']) else None,
            'discount': row.get('Discount') if pd.notna(row.get('Discount')) else None,
            'ratings': float(row['ratings']) if pd.notna(row['ratings']) else None,
            'num_ratings': int(row['num_ratings']) if pd.notna(row['num_ratings']) else None,
            'num_reviews': int(row['num_reviews']) if pd.notna(row['num_reviews']) else None,
            'details': details,
            'type': row['type'],
            'image_url': row.get('image_url') if pd.notna(row.get('image_url')) else None,
            'category_id': int(row['category_id']) if pd.notna(row['category_id']) else None,
            'case_id': c_id if pd.notna(c_id) else None
        }
        products.append(product_doc)

        if pd.notna(p_id) and pd.notna(c_id):
            assignments.append({
                'product_id': p_id,
                'case_id': c_id,
                'assigned_at': now,
                'status': 'active'
            })

    # Bulk upsert products
    print("Migrating products...")
    product_ops = [
        ReplaceOne({'product_id': doc['product_id']}, doc, upsert=True)
        for doc in products
    ]
    db.products.bulk_write(product_ops)
    db.products.create_index('product_id', unique=True)
    db.products.create_index('case_id')

    # Seed cases
    print("Seeding cases...")
    case_ops = [
        ReplaceOne({'case_id': doc['case_id']}, doc, upsert=True)
        for doc in CASE_ROWS
    ]
    db.cases.bulk_write(case_ops)
    db.cases.create_index('case_id', unique=True)

    # Insert initial assignments
    print("Migrating assignments...")
    db.assignments.delete_many({}) # Reset assignments history for migration
    db.assignments.insert_many(assignments)
    db.assignments.create_index('product_id')
    db.assignments.create_index('case_id')
    db.assignments.create_index('status')

    print(f"[SUCCESS] MongoDB Migration Complete:")
    print(f"   - Database: {DB_NAME}")
    print(f"   - Products loaded: {len(products)}")
    print(f"   - Cases seeded: {len(CASE_ROWS)}")
    print(f"   - Assignments logged: {len(assignments)}")

if __name__ == '__main__':
    migrate()
