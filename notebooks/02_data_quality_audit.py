from pathlib import Path
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# Load orders
orders = pd.read_csv(
    RAW_DIR / "orders.csv",
    low_memory=False
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - DATA QUALITY AUDIT")
print("=" * 70)

# 1. Basic information
print("\n1. BASIC DATA INFORMATION")
print("Total rows:", len(orders))
print("Total columns:", len(orders.columns))

# 2. Exact duplicate rows
exact_duplicates = orders.duplicated().sum()

print("\n2. EXACT DUPLICATE ROWS")
print("Exact duplicate rows:", exact_duplicates)

# 3. Duplicate order IDs
duplicate_id_mask = orders["order_id"].duplicated(keep=False)
duplicate_id_records = orders[duplicate_id_mask].copy()

duplicate_id_summary = (
    duplicate_id_records
    .groupby("order_id")
    .size()
    .reset_index(name="record_count")
)

print("\n3. DUPLICATE ORDER IDs")
print("Rows belonging to duplicated IDs:", len(duplicate_id_records))
print("Number of duplicated order IDs:", len(duplicate_id_summary))
duplicate_groups = duplicate_id_records.groupby("order_id")

conflicting_ids = sum(
    (group.drop(columns=["order_id"]).nunique(dropna=False) > 1).any()
    for _, group in duplicate_groups
)

print("IDs with conflicting records:", conflicting_ids)

# 4. City spelling variations
print("\n4. CITY VARIATIONS")

city_counts = (
    orders["city"]
    .value_counts(dropna=False)
    .rename_axis("city")
    .reset_index(name="count")
)

print(city_counts.to_string(index=False))

# 5. Timestamp formats
print("\n5. TIMESTAMP ANALYSIS")

timestamp_text = orders["created_at"].astype("string")

has_utc_z = timestamp_text.str.endswith(
    "Z", na=False
)

has_offset = timestamp_text.str.contains(
    r"[+-]\d{2}:?\d{2}$",
    regex=True,
    na=False
)

has_timezone = has_utc_z | has_offset

print("Total timestamps:", len(timestamp_text))
print("UTC Z timestamps:", has_utc_z.sum())
print("Other timezone-offset timestamps:", has_offset.sum())
print("Naive timestamps:", (~has_timezone).sum())

# 6. Negative GMV / refund investigation
print("\n6. NEGATIVE GMV RECORDS")

negative_gmv = orders[orders["gmv"] < 0].copy()

print("Negative GMV records:", len(negative_gmv))

if "status" in negative_gmv.columns:
    print("\nNegative GMV by status:")
    print(negative_gmv["status"].value_counts())

# 7. Test orders
print("\n7. TEST ORDERS")

test_orders = orders[
    orders["is_test"] == True
].copy()

print("Test orders:", len(test_orders))

# 8. Missing values
print("\n8. MISSING VALUES")

missing_summary = (
    orders.isnull()
    .sum()
    .reset_index()
)

missing_summary.columns = [
    "column",
    "missing_count"
]

missing_summary["missing_percentage"] = (
    missing_summary["missing_count"]
    / len(orders) * 100
).round(2)

print(missing_summary.to_string(index=False))

# 9. Delivery time investigation
print("\n9. DELIVERY TIME")

print(
    "Missing delivered_minutes:",
    orders["delivered_minutes"].isnull().sum()
)

print(
    "Negative delivered_minutes:",
    (orders["delivered_minutes"] < 0).sum()
)

# 10. Save audit outputs
city_counts.to_csv(
    REPORT_DIR / "city_variations.csv",
    index=False
)

missing_summary.to_csv(
    REPORT_DIR / "missing_values_audit.csv",
    index=False
)

duplicate_id_summary.to_csv(
    REPORT_DIR / "duplicate_order_ids.csv",
    index=False
)

print("\n" + "=" * 70)
print("DATA QUALITY AUDIT COMPLETED")
print("Audit files saved in reports folder.")
print("=" * 70)
