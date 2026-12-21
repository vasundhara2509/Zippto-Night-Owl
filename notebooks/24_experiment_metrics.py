
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

orders = pd.read_csv(
    CLEAN_DIR / "orders_with_contribution_margin.csv",
    low_memory=False
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Join assigned customers with their orders
data = orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# Keep only orders on or after assignment date
data = data[
    data["created_at_ist"].dt.date >=
    data["assigned_at"].dt.date
].copy()

# Separate delivered orders
delivered = data[data["status"] == "DELIVERED"].copy()

# Customer-level metrics, retaining customers with zero orders
customer_metrics = assignment[
    ["customer_id", "experiment_group"]
].copy()

customer_metrics = customer_metrics.merge(
    delivered.groupby("customer_id").agg(
        delivered_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_revenue=("net_revenue", "sum"),
        total_margin=("contribution_margin", "sum")
    ),
    on="customer_id",
    how="left"
)

customer_metrics = customer_metrics.fillna(0)

customer_metrics["converted"] = (
    customer_metrics["delivered_orders"] > 0
).astype(int)

# Group-level metrics
summary = customer_metrics.groupby(
    "experiment_group"
).agg(
    assigned_customers=("customer_id", "count"),
    converted_customers=("converted", "sum"),
    delivered_orders=("delivered_orders", "sum"),
    total_gmv=("total_gmv", "sum"),
    total_revenue=("total_revenue", "sum"),
    total_margin=("total_margin", "sum")
).reset_index()

summary["conversion_rate_pct"] = (
    summary["converted_customers"] /
    summary["assigned_customers"] * 100
)

summary["orders_per_assigned_customer"] = (
    summary["delivered_orders"] /
    summary["assigned_customers"]
)

summary["aov"] = (
    summary["total_gmv"] /
    summary["delivered_orders"].replace(0, np.nan)
)

summary["margin_per_assigned_customer"] = (
    summary["total_margin"] /
    summary["assigned_customers"]
)

summary["margin_per_delivered_order"] = (
    summary["total_margin"] /
    summary["delivered_orders"].replace(0, np.nan)
)

print("=" * 70)
print("ZIPPTO NIGHT OWL - POST EXPERIMENT METRICS")
print("=" * 70)

print("\nPOST-ASSIGNMENT ORDER DATE RANGE")
print("First:", data["created_at_ist"].min())
print("Last:", data["created_at_ist"].max())

print("\nGROUP PERFORMANCE")
print(summary.round(2).to_string(index=False))

print("\nCUSTOMER-LEVEL METRICS CREATED")
print("Customers:", len(customer_metrics))

REPORT_DIR.mkdir(exist_ok=True)

summary.to_csv(
    REPORT_DIR / "experiment_group_metrics.csv",
    index=False
)

customer_metrics.to_csv(
    REPORT_DIR / "experiment_customer_metrics.csv",
    index=False
)

print("\nSaved:")
print("reports/experiment_group_metrics.csv")
print("reports/experiment_customer_metrics.csv")

print("\nEXPERIMENT METRICS COMPLETED")
