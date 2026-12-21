from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(RAW_DIR / "orders.csv", low_memory=False)

print("=" * 70)
print("ZIPPTO NIGHT OWL - TIMESTAMP INVESTIGATION")
print("=" * 70)

# Identify timestamp formats
orders["timestamp_has_utc_z"] = (
    orders["created_at"].astype("string").str.endswith("Z", na=False)
)

print("\n1. TIMESTAMP FORMAT BY SOURCE SYSTEM")

format_summary = (
    orders.groupby("source_system")
    .agg(
        total_records=("order_id", "size"),
        utc_z_records=("timestamp_has_utc_z", "sum")
    )
)

format_summary["naive_records"] = (
    format_summary["total_records"] - format_summary["utc_z_records"]
)

print(format_summary.to_string())

# Inspect examples from each source
print("\n2. SAMPLE APP TIMESTAMPS")
print(
    orders.loc[
        orders["source_system"] == "app",
        ["order_id", "created_at", "city"]
    ].head(10).to_string(index=False)
)

print("\n3. SAMPLE LEGACY POS TIMESTAMPS")
print(
    orders.loc[
        orders["source_system"] == "legacy_pos",
        ["order_id", "created_at", "city"]
    ].head(10).to_string(index=False)
)

# Compare duplicate pairs by source
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

print("\n4. DUPLICATE SOURCE SYSTEM PAIRS")

source_pairs = (
    duplicates.groupby("order_id")["source_system"]
    .agg(lambda values: " | ".join(sorted(values.astype(str))))
)

print(source_pairs.value_counts().to_string())

# Check whether timestamp difference is exactly 5 hours 30 minutes
duplicates["created_at_utc"] = pd.to_datetime(
    duplicates["created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

print(
    "\nMissing timestamps after parsing:",
    duplicates["created_at_utc"].isna().sum()
)

timestamp_differences = []

for order_id, group in duplicates.groupby("order_id"):
    if len(group) == 2:
        times = group["created_at_utc"].sort_values()
        difference_minutes = (
            times.iloc[1] - times.iloc[0]
        ).total_seconds() / 60

        timestamp_differences.append({
            "order_id": order_id,
            "difference_minutes": difference_minutes
        })

difference_df = pd.DataFrame(timestamp_differences)

print("\n5. DUPLICATE TIMESTAMP DIFFERENCES")
print(
    difference_df["difference_minutes"]
    .value_counts()
    .head(10)
    .to_string()
)

print("\n6. EXACT 330-MINUTE DIFFERENCES")
print(
    "Number of pairs with 330-minute difference:",
    (difference_df["difference_minutes"] == 330).sum()
)

# Save investigation output
format_summary.to_csv(
    REPORT_DIR / "timestamp_source_summary.csv"
)

difference_df.to_csv(
    REPORT_DIR / "duplicate_timestamp_differences.csv",
    index=False
)

print("\nTimestamp investigation files saved in reports folder.")
print("=" * 70)
