
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(RAW_DIR / "orders.csv", low_memory=False)

print("=" * 70)
print("DUPLICATE ORDER ID INVESTIGATION")
print("=" * 70)

# Identify all records with duplicated order IDs
duplicate_mask = orders["order_id"].duplicated(keep=False)
duplicates = orders[duplicate_mask].copy()

# Sort records so the same order ID appears together
duplicates = duplicates.sort_values("order_id")

# Count records per order ID
id_counts = (
    duplicates.groupby("order_id")
    .size()
    .reset_index(name="record_count")
)

# Identify IDs with conflicting values
conflicting_ids = []

for order_id, group in duplicates.groupby("order_id"):
    other_columns = group.drop(columns=["order_id"])
    if (other_columns.nunique(dropna=False) > 1).any():
        conflicting_ids.append(order_id)

conflicting_records = duplicates[
    duplicates["order_id"].isin(conflicting_ids)
].copy()

print("\n1. DUPLICATE SUMMARY")
print("Total duplicate records:", len(duplicates))
print("Duplicated order IDs:", len(id_counts))
print("Conflicting order IDs:", len(conflicting_ids))
print("Non-conflicting duplicated IDs:", len(id_counts) - len(conflicting_ids))

print("\n2. DUPLICATE RECORD COUNT DISTRIBUTION")
print(id_counts["record_count"].value_counts().sort_index().to_string())

print("\n3. SAMPLE CONFLICTING ORDER IDs")
print(conflicting_records.head(20).to_string(index=False))

print("\n4. STATUS VARIATIONS")
status_variations = (
    duplicates.groupby("order_id")["status"]
    .nunique()
)
print("IDs with multiple statuses:", (status_variations > 1).sum())

print("\n5. SOURCE SYSTEM VARIATIONS")
source_variations = (
    duplicates.groupby("order_id")["source_system"]
    .nunique()
)
print("IDs with multiple source systems:", (source_variations > 1).sum())

# Save investigation results
duplicates.to_csv(
    REPORT_DIR / "all_duplicate_order_records.csv",
    index=False
)

conflicting_records.to_csv(
    REPORT_DIR / "conflicting_order_records.csv",
    index=False
)

id_counts.to_csv(
    REPORT_DIR / "duplicate_order_id_counts.csv",
    index=False
)

print("\nInvestigation files saved in reports folder.")
print("=" * 70)
