from pathlib import Path
import pandas as pd
import json

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "raw"

print("=" * 70)
print("ZIPPTO NIGHT OWL - INITIAL DATA INSPECTION")
print("=" * 70)

# Dataset files
csv_files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for filename in csv_files:
    file_path = DATA_DIR / filename

    print(f"\n{'=' * 70}")
    print(f"FILE: {filename}")
    print("=" * 70)

    df = pd.read_csv(file_path, low_memory=False)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nExact duplicate rows:", df.duplicated().sum())

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))

# Inspect cost sheet JSON
json_path = DATA_DIR / "cost_sheet.json"

print("\n" + "=" * 70)
print("FILE: cost_sheet.json")
print("=" * 70)

with open(json_path, "r", encoding="utf-8") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))

print("\n" + "=" * 70)
print("INITIAL DATA INSPECTION COMPLETED")
print("=" * 70)
