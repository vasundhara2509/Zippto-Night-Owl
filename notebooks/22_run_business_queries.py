
from pathlib import Path
import sqlite3
import pandas as pd
import re

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "data" / "zippto_night_owl.db"
SQL_PATH = PROJECT_DIR / "sql" / "12_business_questions.sql"
OUTPUT_DIR = PROJECT_DIR / "reports" / "sql_results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sql_text = SQL_PATH.read_text(encoding="utf-8")

# Remove SQL comments
sql_text = re.sub(r"--.*", "", sql_text)

# Split SQL statements
queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

print("=" * 65)
print("ZIPPTO NIGHT OWL - SQL BUSINESS ANALYSIS")
print("=" * 65)

with sqlite3.connect(DB_PATH) as connection:

    for index, query in enumerate(queries, start=1):

        question_match = re.search(
            rf"Q{index}\.",
            SQL_PATH.read_text(encoding="utf-8")
        )

        print(f"\nQUESTION {index}")
        print("-" * 65)

        result = pd.read_sql_query(query, connection)

        print(result.to_string(index=False))

        output_file = (
            OUTPUT_DIR / f"Q{index}_result.csv"
        )

        result.to_csv(output_file, index=False)

        print(f"\nSaved: {output_file.name}")

print("\n" + "=" * 65)
print("ALL SQL QUERIES EXECUTED SUCCESSFULLY")
print("=" * 65)
