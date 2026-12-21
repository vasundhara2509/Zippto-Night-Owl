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

assignment["assigned_at"] = (
    pd.to_datetime(assignment["assigned_at"])
    .dt.tz_localize("Asia/Kolkata")
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata")

data = orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# Keep post-assignment orders
data = data[
    data["created_at_ist"].dt.date >=
    data["assigned_at"].dt.date
].copy()

# Week 1 starts on the assignment date
data["days_since_assignment"] = (
    data["created_at_ist"].dt.normalize()
    - data["assigned_at"].dt.normalize()
).dt.days

data["experiment_week"] = (
    data["days_since_assignment"] // 7 + 1
)

# Use delivered orders for business outcomes
delivered = data[
    data["status"] == "DELIVERED"
].copy()

# Weekly metrics per assigned customer.
# Include zero-order customers in every week.
weekly_customers = []

for week in sorted(delivered["experiment_week"].unique()):

    week_orders = delivered[
        delivered["experiment_week"] == week
    ]

    metrics = week_orders.groupby("customer_id").agg(
        delivered_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_margin=("contribution_margin", "sum")
    )

    base = assignment[
        ["customer_id", "experiment_group"]
    ].copy()

    base = base.merge(
        metrics,
        on="customer_id",
        how="left"
    )

    base[["delivered_orders", "total_gmv", "total_margin"]] = (
        base[["delivered_orders", "total_gmv", "total_margin"]]
        .fillna(0)
    )

    base["converted"] = (
        base["delivered_orders"] > 0
    ).astype(int)

    base["experiment_week"] = week

    weekly_customers.append(base)

weekly_customer_data = pd.concat(
    weekly_customers,
    ignore_index=True
)

weekly_summary = (
    weekly_customer_data
    .groupby(["experiment_week", "experiment_group"])
    .agg(
        assigned_customers=("customer_id", "count"),
        converted_customers=("converted", "sum"),
        delivered_orders=("delivered_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_margin=("total_margin", "sum")
    )
    .reset_index()
)

weekly_summary["conversion_rate_pct"] = (
    weekly_summary["converted_customers"]
    / weekly_summary["assigned_customers"] * 100
)

weekly_summary["orders_per_customer"] = (
    weekly_summary["delivered_orders"]
    / weekly_summary["assigned_customers"]
)

weekly_summary["aov"] = (
    weekly_summary["total_gmv"]
    / weekly_summary["delivered_orders"].replace(0, np.nan)
)

weekly_summary["margin_per_customer"] = (
    weekly_summary["total_margin"]
    / weekly_summary["assigned_customers"]
)

# Compare treatment against control for each week
comparison = []

for week in sorted(weekly_summary["experiment_week"].unique()):

    week_data = weekly_summary[
        weekly_summary["experiment_week"] == week
    ].set_index("experiment_group")

    if not {"control", "free_delivery"}.issubset(week_data.index):
        continue

    control = week_data.loc["control"]
    treatment = week_data.loc["free_delivery"]

    comparison.append({
        "experiment_week": week,
        "control_orders_per_customer":
            control["orders_per_customer"],
        "treatment_orders_per_customer":
            treatment["orders_per_customer"],
        "orders_per_customer_lift":
            treatment["orders_per_customer"]
            - control["orders_per_customer"],
        "control_margin_per_customer":
            control["margin_per_customer"],
        "treatment_margin_per_customer":
            treatment["margin_per_customer"],
        "margin_per_customer_lift":
            treatment["margin_per_customer"]
            - control["margin_per_customer"],
        "control_conversion_pct":
            control["conversion_rate_pct"],
        "treatment_conversion_pct":
            treatment["conversion_rate_pct"],
        "conversion_lift_pp":
            treatment["conversion_rate_pct"]
            - control["conversion_rate_pct"]
    })

comparison_df = pd.DataFrame(comparison)

REPORT_DIR.mkdir(exist_ok=True)

weekly_summary.to_csv(
    REPORT_DIR / "experiment_weekly_summary.csv",
    index=False
)

comparison_df.to_csv(
    REPORT_DIR / "experiment_weekly_comparison.csv",
    index=False
)

print("=" * 75)
print("ZIPPTO NIGHT OWL - WEEKLY EXPERIMENT ANALYSIS")
print("=" * 75)

print("\nWEEKLY GROUP PERFORMANCE")
print(weekly_summary.round(3).to_string(index=False))

print("\nTREATMENT LIFT BY WEEK")
print(comparison_df.round(3).to_string(index=False))

print("\nOUTPUT FILES")
print("reports/experiment_weekly_summary.csv")
print("reports/experiment_weekly_comparison.csv")

print("\nWEEKLY EXPERIMENT ANALYSIS COMPLETED")
