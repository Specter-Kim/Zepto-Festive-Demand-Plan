# Zepto Festive Demand Plan

A deterministic, simulated festive-demand planning exercise built from 88 weeks of weekly sales history. The repository contains the SQLite source database, SQL analysis, CSV exports, an independent Python cross-check, a formula-driven stocking-risk workbook, and a decision memo. The data is fictional and does not describe real Zepto sales.

## Rebuild

Run these commands from this directory with Python 3.9 or newer:

```text
python generate_data.py
python export_csv.py
python cross_check.py
python build_workbook.py
```

`export_csv.py` reads the two `-- EXPORT:` sections in `04_plan.sql`, so each CSV query has one source of truth. `build_workbook.py` requires `openpyxl`. `cross_check.py` prints the independent check report; to reproduce the committed output, use `python cross_check.py > python_check_output.txt`.

The SQL scripts are written for SQLite 3.25 or newer. Run `verify.sql` first, then the numbered analysis files using a SQLite client. `06_index.sql` records the query plan before and after creating the SKU index.

## Upload to GitHub

Extract the ZIP, create a public repository named `Zepto Festive Demand Plan` with its default branch set to `main`, and upload the extracted project files (including the `docs` folder) to that branch. The repository itself is the complete deliverable.

## Repository contents

- `zepto_festive.db`, `generate_data.py`, and `verify.sql`: reproducible database and checks.
- `01_foundations.sql`–`06_index.sql`: queries, plan logic, hold-back, and index review.
- `sku_plan.csv` and `focus_weeks.csv`: fixed SQL-derived inputs for Parts B and C.
- `cross_check.py` and `python_check_output.txt`: independent calculations and captured output.
- `zepto_festive_demand_plan.xlsx`: imported CSVs, category comparison, focus statistics, risk formulas, and conditional formatting.
- `docs/decision_memo.md` and `ai_log.md`: decision summary, limitations, and drafting/validation record.

All analysis is illustrative. The top-up estimates assume normally distributed weekly demand with standard deviation scaled by the category uplift; they are not a forecast guarantee.
