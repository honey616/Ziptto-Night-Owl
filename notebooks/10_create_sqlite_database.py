
import pandas as pd
import sqlite3
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Cleaned data folder
DATA_DIR = BASE_DIR / "data" / "cleaned"

# SQLite database path
DB_PATH = BASE_DIR / "zippto_night_owl.db"

# CSV files and their SQL table names
files = {
    "analysis_delivered_orders.csv": "analysis_delivered_orders",
    "analysis_refunds.csv": "analysis_refunds",
    "cleaned_orders_all.csv": "cleaned_orders_all",
    "customers.csv": "customers",
    "stores.csv": "stores",
    "riders.csv": "riders",
    "experiment_assignment.csv": "experiment_assignment",
    "cost_rider_by_hour.csv": "cost_rider_by_hour"
}

# Connect to database
conn = sqlite3.connect(DB_PATH)

for filename, table_name in files.items():

    file_path = DATA_DIR / filename

    if file_path.exists():
        df = pd.read_csv(file_path)

        df.to_sql(
            table_name,
            conn,
            if_exists="replace",
            index=False
        )

        print(f"Imported: {table_name} ({len(df)} rows)")

    else:
        print(f"File not found: {filename}")

conn.close()

print("\nDatabase created successfully!")
print(f"Database location: {DB_PATH}")

