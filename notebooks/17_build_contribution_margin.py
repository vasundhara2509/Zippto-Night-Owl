
from pathlib import Path
import pandas as pd
import json

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# Load datasets
orders = pd.read_csv(
    CLEAN_DIR / "orders_final.csv",
    low_memory=False
)

stores = pd.read_csv(RAW_DIR / "stores.csv")
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("=" * 70)
print("ZIPPTO NIGHT OWL - CONTRIBUTION MARGIN MODEL")
print("=" * 70)

# 1. Parse IST timestamps
orders["created_at_ist"] = (
    pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
)

orders["hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = (
    orders["created_at_ist"].dt.strftime("%Y-%m-%d")
)

# 2. Separate original orders and refund records
refunds = orders[orders["status"] == "REFUNDED"].copy()
delivered = orders[orders["status"] == "DELIVERED"].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

refund_adjustments = (
    refunds.assign(refund_amount=refunds["gmv"].abs())
    .groupby("original_order_id")["refund_amount"]
    .sum()
)

delivered["refund_amount"] = (
    delivered["order_id"]
    .map(refund_adjustments)
    .fillna(0)
)

# 3. Merge store information
delivered = delivered.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

# 4. Merge rider cost by order hour
delivered = delivered.merge(
    rider_costs,
    left_on="hour",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

# 5. Calculate net revenue
gross_margin_rate = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]

delivered["goods_revenue"] = (
    (delivered["gmv"] - delivered["discount"])
    * gross_margin_rate
)

delivered["refund_revenue_adjustment"] = (
    delivered["refund_amount"] * gross_margin_rate
)

delivered["net_revenue"] = (
    delivered["goods_revenue"]
    + delivered["delivery_fee"]
    - delivered["refund_revenue_adjustment"]
)

# 6. Calculate variable costs
delivered["packaging_cost"] = packaging_cost
delivered["rider_cost"] = delivered["rider_cost_per_order"]

# 7. Identify night orders (00:00-03:59 IST)
delivered["is_night_order"] = delivered["hour"].between(0, 3)

# 8. Allocate fixed night store cost
# Assumption: allocate across delivered orders
# for each night-enabled store-night.
night_delivered = delivered[
    delivered["is_night_order"] &
    delivered["night_enabled"].astype(bool)
].copy()

night_counts = (
    night_delivered.groupby(["store_id", "order_date"])
    ["order_id"]
    .transform("count")
)

night_delivered["night_store_cost"] = (
    night_store_cost / night_counts
)

delivered["night_store_cost"] = 0.0

delivered.loc[
    night_delivered.index,
    "night_store_cost"
] = night_delivered["night_store_cost"]

# 9. Calculate contribution margin
delivered["contribution_margin"] = (
    delivered["net_revenue"]
    - delivered["rider_cost"]
    - delivered["packaging_cost"]
    - delivered["night_store_cost"]
)

delivered["contribution_margin_per_order"] = (
    delivered["contribution_margin"]
)

# 10. Create hour bands
def assign_hour_band(hour):
    if 0 <= hour <= 3:
        return "00:00-03:59"
    elif 4 <= hour <= 5:
        return "04:00-05:59"
    elif 6 <= hour <= 21:
        return "06:00-21:59"
    else:
        return "22:00-23:59"

delivered["hour_band"] = delivered["hour"].apply(assign_hour_band)

# 11. Summary by hour band and city
summary = (
    delivered.groupby(["hour_band", "city"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        night_store_cost=("night_store_cost", "sum"),
        contribution_margin=("contribution_margin", "sum")
    )
    .reset_index()
)

summary["margin_per_order"] = (
    summary["contribution_margin"] / summary["orders"]
)

summary["contribution_margin_pct"] = (
    summary["contribution_margin"] /
    summary["net_revenue"].replace(0, pd.NA) * 100
)

# 12. Save detailed and summary datasets
delivered.to_csv(
    CLEAN_DIR / "orders_with_contribution_margin.csv",
    index=False
)

summary.to_csv(
    REPORT_DIR / "contribution_margin_by_hour_city.csv",
    index=False
)

# 13. Print results
print("\n1. MODEL SUMMARY")
print("Delivered orders:", len(delivered))
print("Refunded original orders linked:", (delivered["refund_amount"] > 0).sum())
print("Total GMV:", round(delivered["gmv"].sum(), 2))
print("Total net revenue:", round(delivered["net_revenue"].sum(), 2))
print("Total rider cost:", round(delivered["rider_cost"].sum(), 2))
print("Total packaging cost:", round(delivered["packaging_cost"].sum(), 2))
print("Total night store cost:", round(delivered["night_store_cost"].sum(), 2))
print(
    "Total contribution margin:",
    round(delivered["contribution_margin"].sum(), 2)
)

print("\n2. CONTRIBUTION MARGIN BY HOUR BAND AND CITY")
print(summary.round(2).to_string(index=False))

print("\n3. OUTPUT FILES")
print("data/cleaned/orders_with_contribution_margin.csv")
print("reports/contribution_margin_by_hour_city.csv")

print("\n" + "=" * 70)
print("CONTRIBUTION MARGIN MODEL COMPLETED")
print("=" * 70)
