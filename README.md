# 🌙 Zippto Night Owl – Data Analytics Project

## Project Overview

Zippto Night Owl is a data analytics project focused on understanding late-night food delivery operations, customer behaviour, contribution margin, and the business impact of free-delivery experiments.

The project uses Python, SQL, Pandas, and Streamlit to transform raw operational data into actionable business insights.

## Objectives

- Identify and resolve data quality issues.
- Calculate contribution margin across cities and hourly bands.
- Answer 12 important business questions using SQL.
- Evaluate the impact of free delivery through an experiment.
- Build an interactive business intelligence dashboard.
- Present actionable recommendations for business and finance teams.

## Technology Stack

- Python
- Pandas and NumPy
- SQL and SQLite
- Streamlit
- Plotly
- SciPy and Statsmodels
- Git and GitHub

## Key Business Findings

- Analysed 340,249 raw order records.
- Produced 336,547 unique canonical orders after deduplication.
- Calculated approximately ₹2.66 crore in total contribution margin.
- Identified negative contribution margin during the 00:00–03:59 night band.
- Found that free delivery increased order frequency but reduced contribution margin per customer.
- Built 12 SQL business queries and an interactive dashboard.

## Project Structure

```text
Zippto-Night-Owl/
├── dashboard/
├── data/
│   └── raw/
├── notebooks/
├── reports/
├── screenshots/
├── sql/
├── requirements.txt
└── README.md
```

## Dashboard Preview

See the screenshots in the `screenshots/` folder for the dashboard overview, analysis, and experiment performance.

## How to Run

1. Clone the repository:

```bash
git clone https://github.com/vasundhara2509/Zippto-Night-Owl.git
cd Zippto-Night-Owl
```

2. Create and activate a virtual environment.

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the analysis pipeline in this order:

```bash
python notebooks/06_clean_orders.py
python notebooks/09_final_deduplication.py
python notebooks/11_resolve_cross_source_duplicates.py
python notebooks/17_build_contribution_margin.py
python notebooks/21_create_sql_database.py
```

5. Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

## Business Deliverables

- Data quality audit
- Contribution margin analysis
- 12 SQL business questions
- Free-delivery experiment readout
- Interactive Streamlit dashboard
- CFO recommendation memo
- AI judgment and validation report

## Author

**Data Analytics Project – Zippto Night Owl**

