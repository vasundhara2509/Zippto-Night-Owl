
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(
    CLEAN_DIR / "orders_cleaned.csv",
    low_memory=False
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - CROSS-SOURCE DUPLICATE RESOLUTION")
print("=" * 70)

original_rows = len(orders)

# Prioritize app records for duplicated order IDs.
# All 1,547 app/legacy pairs passed business-field validation.
orders["source_priority"] = orders["source_system"].map({
    "app": 1,
    "legacy_pos": 2
})

# Put app records first, then retain one record per order ID.
orders = orders.sort_values(
    ["order_id", "source_priority"]
).copy()

duplicate_ids_before = orders["order_id"].duplicated().sum()

orders_unique = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

orders_unique = orders_unique.drop(
    columns=["source_priority"]
)

removed_rows = original_rows - len(orders_unique)

print("\n1. RESOLUTION SUMMARY")
print("Rows before:", original_rows)
print("Duplicate order records removed:", removed_rows)
print("Unique orders after resolution:", len(orders_unique))

print("\n2. FINAL DUPLICATE CHECK")
print(
    "Remaining duplicate order IDs:",
    orders_unique["order_id"].duplicated().sum()
)

print("\n3. SOURCE SYSTEM DISTRIBUTION")
print(orders_unique["source_system"].value_counts().to_string())

# Save final unique-order dataset
output_path = CLEAN_DIR / "orders_final.csv"

orders_unique.to_csv(output_path, index=False)

# Save resolution report
summary = pd.DataFrame({
    "metric": [
        "Rows before resolution",
        "Duplicate order records removed",
        "Unique orders after resolution",
        "Remaining duplicate order IDs"
    ],
    "value": [
        original_rows,
        removed_rows,
        len(orders_unique),
        orders_unique["order_id"].duplicated().sum()
    ]
})

summary.to_csv(
    REPORT_DIR / "duplicate_resolution_summary.csv",
    index=False
)

print("\n4. FINAL DATASET")
print(output_path)

print("\n" + "=" * 70)
print("DUPLICATE RESOLUTION COMPLETED")
print("=" * 70)
