
from pathlib import Path
import pandas as pd
import sqlite3

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
DB_DIR = PROJECT_DIR / "data"
DB_PATH = DB_DIR / "zippto_night_owl.db"

tables = {
    "orders": CLEAN_DIR / "orders_final.csv",
    "orders_with_margin": CLEAN_DIR / "orders_with_contribution_margin.csv",
    "customers": RAW_DIR / "customers.csv",
    "stores": RAW_DIR / "stores.csv",
    "riders": RAW_DIR / "riders.csv",
    "experiment_assignment": RAW_DIR / "experiment_assignment.csv",
    "cost_rider_by_hour": RAW_DIR / "cost_rider_by_hour.csv"
}

with sqlite3.connect(DB_PATH) as connection:
    for table_name, file_path in tables.items():
        df = pd.read_csv(file_path, low_memory=False)

        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False
        )

        print(f"Loaded {table_name}: {len(df):,} rows")

    print("\nDatabase tables:")
    cursor = connection.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )

    for row in cursor.fetchall():
        print("-", row[0])

print("\nSQLite database created successfully!")
print("Location:", DB_PATH)
