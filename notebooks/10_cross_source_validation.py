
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
print("CROSS-SOURCE DUPLICATE VALIDATION")
print("=" * 70)

# Select remaining duplicated order IDs
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

# Business fields that should match between duplicate records
comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

results = []

for order_id, group in duplicates.groupby("order_id"):

    source_systems = sorted(group["source_system"].astype(str).tolist())

    business_match = (
        group[comparison_columns]
        .nunique(dropna=False)
        .le(1)
        .all()
    )

    results.append({
        "order_id": order_id,
        "record_count": len(group),
        "source_systems": " | ".join(source_systems),
        "business_fields_match": business_match
    })

validation = pd.DataFrame(results)

# Summarize validation
print("\n1. VALIDATION SUMMARY")
print("Duplicated order IDs:", len(validation))

print(
    "Pairs with matching business fields:",
    validation["business_fields_match"].sum()
)

print(
    "Pairs with business field differences:",
    (~validation["business_fields_match"]).sum()
)

print("\n2. SOURCE SYSTEM PAIR DISTRIBUTION")
print(validation["source_systems"].value_counts().to_string())

print("\n3. RECORD COUNT DISTRIBUTION")
print(validation["record_count"].value_counts().to_string())

print("\n4. SAMPLE NON-MATCHING ORDER IDs")
print(
    validation.loc[
        ~validation["business_fields_match"]
    ].head(20).to_string(index=False)
)

# Save validation results
validation.to_csv(
    REPORT_DIR / "cross_source_validation.csv",
    index=False
)

print("\nValidation report saved:")
print("reports/cross_source_validation.csv")

print("\n" + "=" * 70)
print("CROSS-SOURCE VALIDATION COMPLETED")
print("=" * 70)
