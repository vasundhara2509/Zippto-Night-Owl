from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

files = [
    "orders_final.csv",
    "orders_with_contribution_margin.csv"
]

for filename in files:
    path = (
        PROJECT_DIR / "data" / "cleaned" / filename
        if filename == "orders_final.csv"
        else PROJECT_DIR / "data" / "cleaned" / filename
    )

    print("\n" + "=" * 65)
    print("FILE:", filename)
    print("=" * 65)

    df = pd.read_csv(path, nrows=5, low_memory=False)

    print("\nColumns:")
    for column in df.columns:
        print(column)

    print("\nSample records:")
    print(df.head(2).to_string(index=False))