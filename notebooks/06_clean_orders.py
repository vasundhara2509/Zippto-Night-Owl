from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original data
orders = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - ORDERS CLEANING")
print("=" * 70)

original_rows = len(orders)

# 1. Remove exact duplicate rows only
exact_duplicates = orders.duplicated().sum()
orders = orders.drop_duplicates().copy()

print("\n1. EXACT DUPLICATES")
print("Original rows:", original_rows)
print("Exact duplicate rows removed:", exact_duplicates)
print("Rows remaining:", len(orders))

# 2. Standardize city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

print("\n2. CITY STANDARDIZATION")
print(orders["city"].value_counts(dropna=False).to_string())

# 3. Standardize timestamps to IST
# app timestamps are interpreted as IST (naive local timestamps)
# legacy_pos timestamps contain UTC Z and are converted to IST

orders["created_at_original"] = orders["created_at"]

app_mask = orders["source_system"].eq("app")
legacy_mask = orders["source_system"].eq("legacy_pos")


orders["created_at_ist"] = pd.Series(
    index=orders.index,
    dtype="object"
)

app_mask = orders["source_system"].eq("app")
legacy_mask = orders["source_system"].eq("legacy_pos")

# App timestamps: interpret as IST
app_times = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    format="mixed",
    errors="coerce"
)

orders.loc[app_mask, "created_at_ist"] = (
    app_times
    .dt.tz_localize("Asia/Kolkata")
    .astype(str)
)

# Legacy POS timestamps: UTC to IST
legacy_times = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

orders.loc[legacy_mask, "created_at_ist"] = (
    legacy_times
    .dt.tz_convert("Asia/Kolkata")
    .astype(str)
)


print("\n3. TIMESTAMP STANDARDIZATION")
print("App timestamps processed:", app_mask.sum())
print("Legacy POS timestamps processed:", legacy_mask.sum())
print("Missing standardized timestamps:",
      orders["created_at_ist"].isna().sum())

# 4. Keep duplicate order IDs for further investigation
duplicate_ids_remaining = orders["order_id"].duplicated().sum()

print("\n4. DUPLICATE ORDER ID REVIEW")
print("Duplicate order ID records still present:",
      duplicate_ids_remaining)
print("These are intentionally retained for investigation.")

# 5. Save cleaned stage-one dataset
output_path = CLEAN_DIR / "orders_cleaned_stage1.csv"

orders.to_csv(output_path, index=False)

print("\n5. CLEANED DATASET SAVED")
print(output_path)

print("\nFinal rows:", len(orders))
print("Final columns:", len(orders.columns))

print("\n" + "=" * 70)
print("STAGE 1 CLEANING COMPLETED")
print("=" * 70)
