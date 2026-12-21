from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
FILE = PROJECT_DIR / "data" / "cleaned" / "orders_final.csv"

orders = pd.read_csv(FILE, low_memory=False)

orders["created_at_ist"] = (
    pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
)

orders["hour"] = orders["created_at_ist"].dt.hour

print("\nHOURLY ORDER DISTRIBUTION (IST)")
print(
    orders[orders["status"] == "DELIVERED"]
    .groupby("hour")
    .size()
    .reindex(range(24), fill_value=0)
    .to_string()
)

print("\nTIMESTAMP CHECK")
print("Earliest:", orders["created_at_ist"].min())
print("Latest:", orders["created_at_ist"].max())

print("\nSAMPLE TIMESTAMPS")
print(orders[["order_id", "created_at_ist", "hour"]].head(10).to_string(index=False))