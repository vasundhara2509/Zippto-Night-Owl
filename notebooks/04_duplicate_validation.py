from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(RAW_DIR / "orders.csv", low_memory=False)

print("=" * 70)
print("DUPLICATE ORDER VALIDATION")
print("=" * 70)

# Select records with duplicate order IDs
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

# Standardize city names for comparison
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

duplicates["city_normalized"] = (
    duplicates["city"].str.strip().str.lower().map(city_mapping)
)

# Parse timestamps.
# utc=True treats naive timestamps as UTC for this diagnostic only.
duplicates["created_at_utc"] = pd.to_datetime(
    duplicates["created_at"],
    errors="coerce",
    utc=True
)

# Compare records within each order ID
comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_normalized",
    "created_at_utc",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

comparison = (
    duplicates.groupby("order_id")[comparison_columns]
    .nunique(dropna=False)
)

# An order is a matching pair if every business field agrees
matching_ids = comparison.index[
    (comparison <= 1).all(axis=1)
]

nonmatching_ids = comparison.index[
    ~(comparison <= 1).all(axis=1)
]

print("\n1. VALIDATION RESULTS")
print("Duplicated order IDs:", len(comparison))
print("Matching business records:", len(matching_ids))
print("Non-matching business records:", len(nonmatching_ids))

print("\n2. FIELD-LEVEL DIFFERENCES")
for column in comparison_columns:
    different = (comparison[column] > 1).sum()
    print(f"{column}: {different} order IDs differ")

# Save results
comparison.reset_index().to_csv(
    REPORT_DIR / "duplicate_validation_summary.csv",
    index=False
)

duplicates[duplicates["order_id"].isin(matching_ids)].to_csv(
    REPORT_DIR / "validated_matching_duplicates.csv",
    index=False
)

duplicates[duplicates["order_id"].isin(nonmatching_ids)].to_csv(
    REPORT_DIR / "unresolved_duplicate_records.csv",
    index=False
)

print("\n3. FILES SAVED")
print("duplicate_validation_summary.csv")
print("validated_matching_duplicates.csv")
print("unresolved_duplicate_records.csv")

print("\n" + "=" * 70)
print("VALIDATION COMPLETED")
print("=" * 70)
