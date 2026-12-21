
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(
    CLEAN_DIR / "orders_cleaned_stage1.csv",
    low_memory=False
)

print("=" * 70)
print("POST-CLEANING DUPLICATE AUDIT")
print("=" * 70)

# 1. Identify exact duplicates in cleaned data
duplicate_mask = orders.duplicated(keep=False)
duplicate_records = orders[duplicate_mask].copy()

print("\n1. EXACT DUPLICATE SUMMARY")
print("Duplicate rows including repeated copies:", len(duplicate_records))
print("Extra rows that could be removed:", orders.duplicated().sum())

# 2. Check duplicate order IDs
print("\n2. DUPLICATE ORDER ID SUMMARY")
print(
    "Rows with duplicate order IDs:",
    orders["order_id"].duplicated(keep=False).sum()
)

print(
    "Unique duplicated order IDs:",
    orders.loc[
        orders["order_id"].duplicated(keep=False),
        "order_id"
    ].nunique()
)

# 3. Identify duplicate records by source system
print("\n3. SOURCE SYSTEM DISTRIBUTION")
print(
    duplicate_records["source_system"]
    .value_counts(dropna=False)
    .to_string()
)

# 4. Display sample duplicate records
print("\n4. SAMPLE EXACT DUPLICATE RECORDS")
print(
    duplicate_records[
        [
            "order_id",
            "source_system",
            "city",
            "created_at_original",
            "created_at_ist",
            "gmv",
            "status"
        ]
    ].head(20).to_string(index=False)
)

# 5. Compare duplicate records by order ID
print("\n5. DUPLICATE ORDER ID STATUS CHECK")

duplicate_ids = orders[
    orders["order_id"].duplicated(keep=False)
]

status_counts = (
    duplicate_ids.groupby("order_id")["status"].nunique()
)

print(
    "Duplicated IDs with different statuses:",
    (status_counts > 1).sum()
)

# 6. Save audit details
duplicate_records.to_csv(
    REPORT_DIR / "postclean_exact_duplicates.csv",
    index=False
)

print("\nAudit file saved:")
print("reports/postclean_exact_duplicates.csv")

print("\n" + "=" * 70)
print("POST-CLEANING AUDIT COMPLETED")
print("=" * 70)
