
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
CLEAN_DIR = PROJECT_DIR / "data" / "cleaned"
REPORT_DIR = PROJECT_DIR / "reports"

customers = pd.read_csv(
    REPORT_DIR / "experiment_customer_metrics.csv"
)

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

orders = pd.read_csv(
    CLEAN_DIR / "orders_with_contribution_margin.csv",
    low_memory=False
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce",
    utc=True
).dt.tz_convert("Asia/Kolkata")

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

data = orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

data = data[
    data["created_at_ist"].dt.date >=
    data["assigned_at"].dt.date
].copy()

delivered = data[data["status"] == "DELIVERED"].copy()

control = customers[
    customers["experiment_group"] == "control"
].copy()

treatment = customers[
    customers["experiment_group"] == "free_delivery"
].copy()

control_orders = delivered[
    delivered["experiment_group"] == "control"
]

treatment_orders = delivered[
    delivered["experiment_group"] == "free_delivery"
]


def welch_test_ci(control_values, treatment_values):
    """Difference = treatment mean - control mean."""

    control_values = np.asarray(control_values, dtype=float)
    treatment_values = np.asarray(treatment_values, dtype=float)

    difference = treatment_values.mean() - control_values.mean()

    n1 = len(control_values)
    n2 = len(treatment_values)

    var1 = control_values.var(ddof=1)
    var2 = treatment_values.var(ddof=1)

    se = np.sqrt(var1 / n1 + var2 / n2)

    df = (
        (var1 / n1 + var2 / n2) ** 2
        /
        (
            (var1 / n1) ** 2 / (n1 - 1)
            +
            (var2 / n2) ** 2 / (n2 - 1)
        )
    )

    t_stat = difference / se
    p_value = 2 * stats.t.sf(abs(t_stat), df)

    critical = stats.t.ppf(0.975, df)

    return {
        "control_mean": control_values.mean(),
        "treatment_mean": treatment_values.mean(),
        "difference": difference,
        "ci_lower": difference - critical * se,
        "ci_upper": difference + critical * se,
        "p_value": p_value
    }


def conversion_test(control_values, treatment_values):
    """Two-proportion z-test and approximate 95% CI."""

    x1 = int(np.sum(control_values))
    x2 = int(np.sum(treatment_values))

    n1 = len(control_values)
    n2 = len(treatment_values)

    p1 = x1 / n1
    p2 = x2 / n2

    difference = p2 - p1

    pooled = (x1 + x2) / (n1 + n2)

    se_test = np.sqrt(
        pooled * (1 - pooled) * (1 / n1 + 1 / n2)
    )

    z_stat = difference / se_test
    p_value = 2 * stats.norm.sf(abs(z_stat))

    se_ci = np.sqrt(
        p1 * (1 - p1) / n1 +
        p2 * (1 - p2) / n2
    )

    return {
        "control_mean": p1,
        "treatment_mean": p2,
        "difference": difference,
        "ci_lower": difference - 1.96 * se_ci,
        "ci_upper": difference + 1.96 * se_ci,
        "p_value": p_value
    }


results = []

# 1. Conversion rate
result = conversion_test(
    control["converted"],
    treatment["converted"]
)
results.append({"metric": "Conversion rate", **result})

# 2. Orders per assigned customer
result = welch_test_ci(
    control["delivered_orders"],
    treatment["delivered_orders"]
)
results.append({"metric": "Orders per customer", **result})

# 3. Contribution margin per assigned customer
result = welch_test_ci(
    control["total_margin"],
    treatment["total_margin"]
)
results.append({"metric": "Margin per customer", **result})

# 4. AOV, conditional on delivered orders
result = welch_test_ci(
    control_orders["gmv"],
    treatment_orders["gmv"]
)
results.append({"metric": "AOV per delivered order", **result})

# 5. Margin per delivered order, conditional on delivered orders
result = welch_test_ci(
    control_orders["contribution_margin"],
    treatment_orders["contribution_margin"]
)
results.append({"metric": "Margin per delivered order", **result})

results_df = pd.DataFrame(results)

# Display rates as percentages for conversion
print("=" * 85)
print("ZIPPTO NIGHT OWL - EXPERIMENT STATISTICAL TESTS")
print("=" * 85)

for _, row in results_df.iterrows():
    print(f"\nMETRIC: {row['metric']}")
    print(f"Control mean:   {row['control_mean']:.4f}")
    print(f"Treatment mean: {row['treatment_mean']:.4f}")
    print(f"Difference:     {row['difference']:.4f}")
    print(
        f"95% CI:         "
        f"[{row['ci_lower']:.4f}, {row['ci_upper']:.4f}]"
    )
    print(f"P-value:        {row['p_value']:.6f}")
    print(
        "Significant at 5%:",
        "YES" if row["p_value"] < 0.05 else "NO"
    )

results_df.to_csv(
    REPORT_DIR / "experiment_statistical_tests.csv",
    index=False
)

print("\nSaved: reports/experiment_statistical_tests.csv")
print("\nSTATISTICAL TESTS COMPLETED")
