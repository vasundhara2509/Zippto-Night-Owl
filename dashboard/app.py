from pathlib import Path
import subprocess
import sys
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl | Business Dashboard",
    page_icon="🌙",
    layout="wide"
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "zippto_night_owl.db"
def ensure_database():
    required_tables = {
        "orders_with_margin",
        "experiment_assignment"
    }

    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            existing_tables = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }

        if required_tables.issubset(existing_tables):
            return

    st.info("Preparing dashboard data. First deployment may take a few minutes.")

    scripts = [
        "06_clean_orders.py",
        "09_final_deduplication.py",
        "11_resolve_cross_source_duplicates.py",
        "17_build_contribution_margin.py",
        "21_create_sql_database.py"
    ]

    for script in scripts:
        script_path = PROJECT_DIR / "notebooks" / script

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            st.error(f"Database preparation failed at {script}")
            st.code(result.stderr)
            st.stop()

    st.success("Dashboard database created successfully!")


ensure_database()
st.title("🌙 Zippto Night Owl")
st.subheader("Business Performance & Night Operations Dashboard")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------


@st.cache_data
def load_data():
    with sqlite3.connect(DB_PATH) as connection:
        orders = pd.read_sql_query(
            "SELECT * FROM orders_with_margin",
            connection
        )

    assignment = pd.read_sql_query(
    """
    SELECT customer_id, experiment_group, assigned_at
    FROM experiment_assignment
    """,
    connection
)

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"],
        utc=True,
        errors="coerce"
    ).dt.tz_convert("Asia/Kolkata")

    orders = orders.merge(
        assignment,
        on="customer_id",
        how="left"
    )
    orders["assigned_at"] = (
    pd.to_datetime(orders["assigned_at"])
    .dt.tz_localize("Asia/Kolkata")
)
    orders["week"] = (
        orders["created_at_ist"]
        .dt.strftime("%Y-W%V")
    )

    return orders
orders = load_data()
filtered = orders.copy()


# --------------------------------------------------
# FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

hour_bands = (
    ["All"] +
    sorted(orders["hour_band"].dropna().unique().tolist())
)

selected_hour = st.sidebar.selectbox(
    "Select Hour Band",
    hour_bands
)

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[
        filtered["city"] == selected_city
    ]

if selected_hour != "All":
    filtered = filtered[
        filtered["hour_band"] == selected_hour
    ]

weeks = ["All"] + sorted(
    orders["week"].dropna().unique().tolist()
)

selected_week = st.sidebar.selectbox(
    "Select Week",
    weeks
)

experiment_groups = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

selected_group = st.sidebar.selectbox(
    "Experiment Group",
    experiment_groups
)

if selected_week != "All":
    filtered = filtered[
        filtered["week"] == selected_week
    ]

if selected_group != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_group
    ]



# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

aov = total_gmv / total_orders if total_orders else 0

margin_per_order = (
    filtered["contribution_margin"].sum() / total_orders
    if total_orders else 0
)

repeat_customers = (
    filtered.groupby("customer_id")["order_id"]
    .count()
    .gt(1)
    .sum()
)

unique_customers = filtered["customer_id"].nunique()

repeat_rate = (
    repeat_customers / unique_customers * 100
    if unique_customers else 0
)

on_time_orders = (
    filtered["delivered_minutes"] <=
    filtered["promised_minutes"]
).sum()

on_time_rate = (
    on_time_orders / total_orders * 100
    if total_orders else 0
)

st.markdown("### Key Performance Indicators")

col1, col2, col3 = st.columns(3)
col4, col5, col6 = st.columns(3)

col1.metric("Delivered Orders", f"{total_orders:,}")
col2.metric("Total GMV", f"₹{total_gmv:,.0f}")
col3.metric("Average Order Value", f"₹{aov:,.2f}")

col4.metric("Margin / Order", f"₹{margin_per_order:,.2f}")
col5.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
col6.metric("On-Time Delivery", f"{on_time_rate:.2f}%")


# --------------------------------------------------
# CONTRIBUTION MARGIN BY CITY
# --------------------------------------------------

st.markdown("### Contribution Margin by City")

city_summary = (
    filtered.groupby("city")
    .agg(
        contribution_margin=("contribution_margin", "sum"),
        orders=("order_id", "count")
    )
    .reset_index()
)

fig_city = px.bar(
    city_summary,
    x="city",
    y="contribution_margin",
    color="city",
    title="Contribution Margin by City"
)

st.plotly_chart(fig_city, use_container_width="stretch")

# --------------------------------------------------
# HOURLY PERFORMANCE
# --------------------------------------------------

st.markdown("### Hourly Performance")

hour_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        margin=("contribution_margin", "sum")
    )
    .reset_index()
)

fig_hour = px.bar(
    hour_summary,
    x="hour_band",
    y="margin",
    color="hour_band",
    title="Contribution Margin by Hour Band"
)

st.plotly_chart(fig_hour, use_container_width=True)

# --------------------------------------------------
# ORDER DRILLDOWN
# --------------------------------------------------

st.markdown("### Order-Level Details")

columns_to_show = [
    "order_id",
    "customer_id",
    "city",
    "created_at_ist",
    "gmv",
    "net_revenue",
    "contribution_margin",
    "hour_band"
]

st.dataframe(
    filtered[columns_to_show],
    use_container_width=True,
    hide_index=True
)

st.caption("Zippto Night Owl | Business Analytics Dashboard")

# --------------------------------------------------
# EXPERIMENT GROUP PERFORMANCE
# --------------------------------------------------

st.markdown("### Experiment Group Performance")

experiment_data = filtered[
    filtered["created_at_ist"] >= filtered["assigned_at"]
].copy()

if not experiment_data.empty:

    experiment_summary = (
        experiment_data.groupby("experiment_group")
        .agg(
            delivered_orders=("order_id", "count"),
            total_gmv=("gmv", "sum"),
            contribution_margin=("contribution_margin", "sum")
        )
        .reset_index()
    )

    experiment_summary["margin_per_order"] = (
        experiment_summary["contribution_margin"] /
        experiment_summary["delivered_orders"]
    )

    fig_experiment = px.bar(
        experiment_summary,
        x="experiment_group",
        y="margin_per_order",
        color="experiment_group",
        title="Contribution Margin per Order by Experiment Group",
        labels={
            "experiment_group": "Experiment Group",
            "margin_per_order": "Margin per Order (₹)"
        },
        text_auto=".2f"
    )

    st.plotly_chart(
        fig_experiment,
        width="stretch"
    )

else:
    st.info("Experiment group information is unavailable.")
