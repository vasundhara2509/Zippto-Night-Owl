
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
print("ZIPPTO NIGHT OWL - REFUND INVESTIGATION")
print("=" * 70)

# Select refunded orders
refunds = orders[orders["status"] == "REFUNDED"].copy()

print("\n1. REFUND SUMMARY")
print("Total refund records:", len(refunds))
print("Total negative GMV:", round(refunds["gmv"].sum(), 2))
print("Average refund GMV:", round(refunds["gmv"].mean(), 2))
print("Minimum refund GMV:", round(refunds["gmv"].min(), 2))
print("Maximum refund GMV:", round(refunds["gmv"].max(), 2))

# 2. Refund IDs ending with -R
refunds["possible_original_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

original_ids = set(orders["order_id"])

refunds["matching_original_exists"] = (
    refunds["possible_original_id"].isin(original_ids)
)

print("\n2. REFUND ID INVESTIGATION")
print(
    "Refund IDs ending in -R:",
    refunds["order_id"].str.endswith("-R").sum()
)
print(
    "Possible matching original IDs:",
    refunds["matching_original_exists"].sum()
)

# 3. Refunds by city
print("\n3. REFUNDS BY CITY")
print(
    refunds.groupby("city")
    .agg(
        refund_orders=("order_id", "count"),
        refund_gmv=("gmv", "sum")
    )
    .round(2)
    .to_string()
)

# 4. Refunds by hour
refunds["created_at_ist"] = pd.to_datetime(
    refunds["created_at_ist"],
    errors="coerce"
)

refunds["hour_ist"] = refunds["created_at_ist"].dt.hour

print("\n4. REFUNDS BY HOUR")
print(
    refunds.groupby("hour_ist")
    .agg(
        refund_orders=("order_id", "count"),
        refund_gmv=("gmv", "sum")
    )
    .round(2)
    .to_string()
)

# 5. Refund amount distribution
print("\n5. REFUND AMOUNT SUMMARY")
print(
    refunds["gmv"]
    .abs()
    .describe()
    .round(2)
    .to_string()
)

# 6. Sample refund records
print("\n6. SAMPLE REFUND RECORDS")
print(
    refunds[
        [
            "order_id",
            "customer_id",
            "store_id",
            "city",
            "created_at_ist",
            "gmv",
            "delivery_fee",
            "source_system"
        ]
    ].head(15).to_string(index=False)
)

# 7. Save refund report
refunds.to_csv(
    REPORT_DIR / "refund_investigation.csv",
    index=False
)

print("\nRefund investigation saved:")
print("reports/refund_investigation.csv")

print("\n" + "=" * 70)
print("REFUND INVESTIGATION COMPLETED")
print("=" * 70)
