
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(
    CLEAN_DIR / "orders_final.csv",
    low_memory=False
)

print("=" * 70)
print("REFUND TO ORIGINAL ORDER VALIDATION")
print("=" * 70)

# Separate refunds and non-refund orders
refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] != "REFUNDED"].copy()

# Remove -R suffix to identify the original order ID
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

# Rename original order columns
originals = originals.rename(columns={
    "order_id": "original_order_id",
    "customer_id": "original_customer_id",
    "store_id": "original_store_id",
    "city": "original_city",
    "gmv": "original_gmv",
    "discount": "original_discount",
    "status": "original_status"
})

# Match refunds to original orders
matched = refunds.merge(
    originals[
        [
            "original_order_id",
            "original_customer_id",
            "original_store_id",
            "original_city",
            "original_gmv",
            "original_discount",
            "original_status"
        ]
    ],
    on="original_order_id",
    how="left",
    indicator=True
)

# Validate matching fields
matched["original_found"] = matched["_merge"] == "both"

matched["customer_matches"] = (
    matched["customer_id"] == matched["original_customer_id"]
)

matched["store_matches"] = (
    matched["store_id"] == matched["original_store_id"]
)

matched["city_matches"] = (
    matched["city"] == matched["original_city"]
)

matched["refund_amount_matches"] = (
    (matched["gmv"] + matched["original_gmv"]).abs() <= 0.01
)

print("\n1. REFUND LINK SUMMARY")
print("Total refunds:", len(matched))
print("Original orders found:", matched["original_found"].sum())
print("Missing original orders:", (~matched["original_found"]).sum())

print("\n2. CUSTOMER AND STORE VALIDATION")
print("Customer matches:", matched["customer_matches"].sum())
print("Store matches:", matched["store_matches"].sum())
print("City matches:", matched["city_matches"].sum())

print("\n3. REFUND AMOUNT VALIDATION")
print(
    "Refund amount equals negative original GMV:",
    matched["refund_amount_matches"].sum()
)

print("\n4. ORIGINAL ORDER STATUS")
print(
    matched["original_status"]
    .value_counts(dropna=False)
    .to_string()
)

# Save detailed validation
matched.to_csv(
    REPORT_DIR / "refund_link_validation.csv",
    index=False
)

print("\n5. REPORT SAVED")
print("reports/refund_link_validation.csv")

print("\n" + "=" * 70)
print("REFUND LINK VALIDATION COMPLETED")
print("=" * 70)
