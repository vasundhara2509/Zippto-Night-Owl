
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

orders = pd.read_csv(
    CLEAN_DIR / "orders_final.csv",
    low_memory=False
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata")

print("=" * 65)
print("ZIPPTO NIGHT OWL - EXPERIMENT INITIAL AUDIT")
print("=" * 65)

print("\n1. EXPERIMENT GROUP SIZE")
print(assignment["experiment_group"].value_counts(dropna=False))

print("\n2. ASSIGNMENT DATE")
print(assignment["assigned_at"].value_counts(dropna=False))

print("\n3. UNIQUE CUSTOMER CHECK")
print("Assignment rows:", len(assignment))
print("Unique assigned customers:", assignment["customer_id"].nunique())
print("Duplicate customer assignments:",
      assignment["customer_id"].duplicated().sum())

print("\n4. ASSIGNMENT GROUP BALANCE")
print(
    assignment.groupby("experiment_group")
    .agg(
        customers=("customer_id", "nunique"),
        first_assignment=("assigned_at", "min"),
        last_assignment=("assigned_at", "max")
    )
)

print("\n5. ORDER STATUS BY EXPERIMENT GROUP")

experiment_orders = orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

print(
    experiment_orders.groupby(
        ["experiment_group", "status"]
    ).size().unstack(fill_value=0)
)

print("\n6. ORDER DATE RANGE BY GROUP")

print(
    experiment_orders.groupby("experiment_group")
    .agg(
        total_orders=("order_id", "count"),
        first_order=("created_at_ist", "min"),
        last_order=("created_at_ist", "max"),
        unique_customers=("customer_id", "nunique")
    )
)

print("\n" + "=" * 65)
print("INITIAL EXPERIMENT AUDIT COMPLETED")
print("=" * 65)
