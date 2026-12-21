
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

input_path = CLEAN_DIR / "orders_cleaned_stage1.csv"
output_path = CLEAN_DIR / "orders_cleaned.csv"

orders = pd.read_csv(input_path, low_memory=False)

print("=" * 70)
print("ZIPPTO NIGHT OWL - FINAL DEDUPLICATION")
print("=" * 70)

original_rows = len(orders)

# Remove only records identical across every column
exact_duplicates = orders.duplicated().sum()

orders = orders.drop_duplicates().copy()

removed_rows = original_rows - len(orders)

print("\n1. DEDUPLICATION RESULTS")
print("Rows before:", original_rows)
print("Exact duplicate rows removed:", removed_rows)
print("Rows after:", len(orders))

# Keep unresolved duplicate order IDs for separate investigation
duplicate_mask = orders["order_id"].duplicated(keep=False)

print("\n2. UNRESOLVED ORDER ID DUPLICATES")
print("Rows with duplicate order IDs:", duplicate_mask.sum())
print("Unique duplicated order IDs:",
      orders.loc[duplicate_mask, "order_id"].nunique())

# Save final cleaned dataset
orders.to_csv(output_path, index=False)

# Save a short cleaning summary
summary = pd.DataFrame({
    "metric": [
        "Rows before deduplication",
        "Exact duplicate rows removed",
        "Rows after deduplication",
        "Rows with duplicated order IDs",
        "Unique duplicated order IDs"
    ],
    "value": [
        original_rows,
        removed_rows,
        len(orders),
        duplicate_mask.sum(),
        orders.loc[duplicate_mask, "order_id"].nunique()
    ]
})

summary.to_csv(
    REPORT_DIR / "final_deduplication_summary.csv",
    index=False
)

print("\n3. OUTPUT FILE")
print(output_path)

print("\n" + "=" * 70)
print("FINAL DEDUPLICATION COMPLETED")
print("=" * 70)
