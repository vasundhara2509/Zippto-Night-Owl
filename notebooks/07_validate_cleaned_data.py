
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"

orders = pd.read_csv(
    CLEAN_DIR / "orders_cleaned_stage1.csv",
    low_memory=False
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - CLEANED DATA VALIDATION")
print("=" * 70)

# 1. Dataset size
print("\n1. DATASET SIZE")
print("Total rows:", len(orders))
print("Total columns:", len(orders.columns))

# 2. Exact duplicates
print("\n2. EXACT DUPLICATE CHECK")
print("Exact duplicate rows:", orders.duplicated().sum())

# 3. City validation
print("\n3. CITY VALIDATION")
print(orders["city"].value_counts(dropna=False).to_string())
print("Missing city values:", orders["city"].isna().sum())

# 4. Timestamp validation
print("\n4. TIMESTAMP VALIDATION")
print(
    "Missing standardized timestamps:",
    orders["created_at_ist"].isna().sum()
)

print("\nSample standardized timestamps:")
print(
    orders[
        ["source_system", "created_at_original", "created_at_ist"]
    ].head(10).to_string(index=False)
)

# 5. Duplicate order IDs
print("\n5. DUPLICATE ORDER ID CHECK")
print(
    "Duplicate order ID records:",
    orders["order_id"].duplicated(keep=False).sum()
)
print(
    "Unique duplicated order IDs:",
    orders.loc[
        orders["order_id"].duplicated(keep=False),
        "order_id"
    ].nunique()
)

# 6. Refund validation
print("\n6. REFUND VALIDATION")
print("Negative GMV records:", (orders["gmv"] < 0).sum())
print(
    "Negative GMV with REFUNDED status:",
    (
        (orders["gmv"] < 0) &
        (orders["status"] == "REFUNDED")
    ).sum()
)

# 7. Test orders
print("\n7. TEST ORDER CHECK")
print("Test orders retained:", orders["is_test"].sum())

# 8. Missing values
print("\n8. MISSING VALUE SUMMARY")
print(orders.isna().sum().to_string())

print("\n" + "=" * 70)
print("CLEANED DATA VALIDATION COMPLETED")
print("=" * 70)
