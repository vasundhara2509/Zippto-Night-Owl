
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

orders = pd.read_csv(
    CLEAN_DIR / "orders_final.csv",
    low_memory=False
)

refunds = orders[orders["status"] == "REFUNDED"].copy()
originals = orders[orders["status"] == "DELIVERED"].copy()

# Extract original order ID from refund ID
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

originals = originals.rename(columns={
    "order_id": "original_order_id",
    "gmv": "original_gmv",
    "discount": "original_discount",
    "delivery_fee": "original_delivery_fee"
})

# Match refund records to original orders
matched = refunds.merge(
    originals[
        [
            "original_order_id",
            "original_gmv",
            "original_discount",
            "original_delivery_fee"
        ]
    ],
    on="original_order_id",
    how="left"
)

# Calculate refund amount and comparison ratios
matched["refund_amount"] = matched["gmv"].abs()

matched["original_net_gmv"] = (
    matched["original_gmv"] - matched["original_discount"]
)

matched["refund_vs_original_gmv_pct"] = (
    matched["refund_amount"] /
    matched["original_gmv"].abs() * 100
)

matched["refund_vs_net_gmv_pct"] = (
    matched["refund_amount"] /
    matched["original_net_gmv"].abs() * 100
)

# Categorize refund amounts
matched["refund_category"] = "Other / Partial"

matched.loc[
    (matched["refund_amount"] - matched["original_gmv"].abs()).abs() <= 0.01,
    "refund_category"
] = "Full GMV refund"

matched.loc[
    (matched["refund_amount"] - matched["original_net_gmv"].abs()).abs() <= 0.01,
    "refund_category"
] = "Net GMV refund"

print("=" * 70)
print("REFUND AMOUNT ANALYSIS")
print("=" * 70)

print("\n1. REFUND COMPARISON SUMMARY")
print("Total refunds:", len(matched))
print("Total refund value:", round(matched["refund_amount"].sum(), 2))

print("\n2. REFUND CATEGORY DISTRIBUTION")
print(
    matched["refund_category"]
    .value_counts()
    .to_string()
)

print("\n3. REFUND PERCENTAGE SUMMARY")
print(
    matched[
        [
            "refund_vs_original_gmv_pct",
            "refund_vs_net_gmv_pct"
        ]
    ].describe().round(2).to_string()
)

print("\n4. SAMPLE REFUND COMPARISONS")
print(
    matched[
        [
            "original_order_id",
            "original_gmv",
            "original_discount",
            "original_net_gmv",
            "refund_amount",
            "refund_vs_original_gmv_pct",
            "refund_category"
        ]
    ].head(20).round(2).to_string(index=False)
)

print("\n5. REFUNDS LARGER THAN ORIGINAL GMV")
print(
    (
        matched["refund_amount"] >
        matched["original_gmv"].abs() + 0.01
    ).sum()
)

# Save detailed analysis
matched.to_csv(
    REPORT_DIR / "refund_amount_analysis.csv",
    index=False
)

print("\nReport saved:")
print("reports/refund_amount_analysis.csv")

print("\n" + "=" * 70)
print("REFUND AMOUNT ANALYSIS COMPLETED")
print("=" * 70)
