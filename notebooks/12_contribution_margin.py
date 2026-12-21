
from pathlib import Path
import pandas as pd
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"

orders = pd.read_csv(
    CLEAN_DIR / "orders_final.csv",
    low_memory=False
)

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

rider_costs = pd.read_csv(
    RAW_DIR / "cost_rider_by_hour.csv"
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - CONTRIBUTION MARGIN INPUT AUDIT")
print("=" * 70)

# 1. Order status distribution
print("\n1. ORDER STATUS DISTRIBUTION")
print(
    orders["status"]
    .value_counts(dropna=False)
    .to_string()
)

# 2. GMV and discount by status

print("\n2. GMV AND DISCOUNT BY STATUS")

status_summary = (
    orders.groupby("status")
    .agg(
        order_records=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_discount=("discount", "sum"),
        negative_gmv_records=("gmv", lambda x: (x < 0).sum()),
        missing_delivery_time=("delivered_minutes", lambda x: x.isna().sum())
    )
)

print(status_summary.to_string())


# 3. Delivery time by status
print("\n3. DELIVERY TIME BY STATUS")
print(
    orders.groupby("status")["delivered_minutes"]
    .agg(["count", "mean", "median", "min", "max"])
    .round(2)
    .to_string()
)

# 4. Cost sheet
print("\n4. COST SHEET")
for key, value in cost_sheet.items():
    print(f"{key}: {value}")

# 5. Rider cost by hour
print("\n5. RIDER COST BY HOUR")
print(rider_costs.to_string(index=False))

# 6. Night order volume by status
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce"
)

orders["hour_ist"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    orders["hour_ist"].between(0, 3)
]

print("\n6. NIGHT ORDERS BY STATUS (00:00-03:59 IST)")
print(
    night_orders["status"]
    .value_counts(dropna=False)
    .to_string()
)

# 7. Store and city consistency
print("\n7. STORE/CITY VALIDATION")
stores = pd.read_csv(RAW_DIR / "stores.csv")

print("Unique stores in orders:", orders["store_id"].nunique())
print("Stores in store master:", stores["store_id"].nunique())
print("Night-enabled stores:", stores["night_enabled"].sum())

print("\n" + "=" * 70)
print("INPUT AUDIT COMPLETED")
print("=" * 70)
