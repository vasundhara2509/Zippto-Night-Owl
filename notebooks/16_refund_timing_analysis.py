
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
print("ZIPPTO NIGHT OWL - REFUND TIMING ANALYSIS")
print("=" * 70)

# Separate original orders and refunds
refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] == "DELIVERED"].copy()

# Link refund to original order
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

originals = originals[
    ["order_id", "created_at_ist", "city", "gmv"]
].rename(columns={
    "order_id": "original_order_id",
    "created_at_ist": "original_created_at_ist",
    "city": "original_city",
    "gmv": "original_gmv"
})

matched = refunds.merge(
    originals,
    on="original_order_id",
    how="left"
)

# Parse timestamps
matched["refund_created_at_ist"] = pd.to_datetime(
    matched["created_at_ist"],
    errors="coerce",
    utc=True
)

matched["original_created_at_ist"] = pd.to_datetime(
    matched["original_created_at_ist"],
    errors="coerce",
    utc=True
)

# Calculate elapsed time
matched["hours_to_refund"] = (
    matched["refund_created_at_ist"] -
    matched["original_created_at_ist"]
).dt.total_seconds() / 3600

matched["days_to_refund"] = (
    matched["hours_to_refund"] / 24
)

# Refund timing categories
matched["refund_timing"] = "Unknown"

matched.loc[
    matched["hours_to_refund"] < 0,
    "refund_timing"
] = "Before original order"

matched.loc[
    matched["hours_to_refund"].between(0, 24, inclusive="both"),
    "refund_timing"
] = "Within 24 hours"

matched.loc[
    matched["hours_to_refund"].gt(24) &
    matched["hours_to_refund"].le(168),
    "refund_timing"
] = "1 to 7 days"

matched.loc[
    matched["hours_to_refund"] > 168,
    "refund_timing"
] = "After 7 days"

print("\n1. TIMESTAMP VALIDATION")
print("Refunds:", len(matched))
print("Missing original timestamps:",
      matched["original_created_at_ist"].isna().sum())
print("Missing refund timestamps:",
      matched["refund_created_at_ist"].isna().sum())

print("\n2. TIME BETWEEN ORDER AND REFUND (HOURS)")
print(
    matched["hours_to_refund"]
    .describe()
    .round(2)
    .to_string()
)

print("\n3. REFUND TIMING DISTRIBUTION")
print(
    matched["refund_timing"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n4. REFUNDS BY ORIGINAL ORDER HOUR")
matched["original_order_hour"] = (
    matched["original_created_at_ist"].dt.hour
)

print(
    matched.groupby("original_order_hour")
    .agg(
        refund_count=("order_id", "count"),
        refund_value=("gmv", lambda x: x.abs().sum())
    )
    .round(2)
    .to_string()
)

print("\n5. REFUNDS BY REFUND RECORD HOUR")
matched["refund_hour"] = (
    matched["refund_created_at_ist"].dt.hour
)

print(
    matched.groupby("refund_hour")
    .agg(
        refund_count=("order_id", "count"),
        refund_value=("gmv", lambda x: x.abs().sum())
    )
    .round(2)
    .to_string()
)

# Save detailed results
matched.to_csv(
    REPORT_DIR / "refund_timing_analysis.csv",
    index=False
)

print("\nReport saved:")
print("reports/refund_timing_analysis.csv")

print("\n" + "=" * 70)
print("REFUND TIMING ANALYSIS COMPLETED")
print("=" * 70)

