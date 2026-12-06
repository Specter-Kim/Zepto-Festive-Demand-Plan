# Zepto Festive Demand Plan

This repository turns a fixed, simulated sales history into a four-week festive stocking plan. It focuses on a practical risk: recorded sales are lower than customer demand during stock-outs, so unfiltered festive history can understate what to order. The data is fictional and does not represent actual Zepto sales.

## What the analysis does

The database contains 20 established SKUs across four categories, a new launch without sales history, 88 weeks of sales, and supplier commitments for the established SKUs. The planning logic uses only clean sales weeks (`stockout_days = 0`) when estimating:

- Each SKU's current baseline from weeks 77–88.
- Each eligible SKU's festive uplift from weeks 37–40 relative to weeks 25–36.
- A category uplift as the plain average of eligible SKU uplifts.
- A weekly plan by applying the category uplift to each SKU's current baseline.

The eight focus SKUs are selected as the top two sellers in each category during last year's festive weeks. A separate hold-back query checks the baseline method against weeks 85–88. Results should be interpreted as an exercise on simulated data, not as a real demand forecast.

## Reproducible workflow

Run the following from the repository folder with Python 3.9 or newer:

```text
python generate_data.py
python export_csv.py
python cross_check.py > python_check_output.txt
python build_workbook.py
```

1. **Create and verify the source data.** `generate_data.py` recreates the deterministic SQLite database. Run `verify.sql` in a SQLite 3.25+ client to inspect table sizes and the calendar split.
2. **Build the SQL plan.** The numbered SQL files cover basic filters, joins, seasonal stock-out incidence, window rankings, the plan, a hold-back check, and an index comparison. In `04_plan.sql`, the two `-- EXPORT:` markers identify the queries used by `export_csv.py`. This keeps the CSVs tied to the documented SQL instead of maintaining a second copy of each export query.
3. **Cross-check independently.** `cross_check.py` loads the sales rows once, then uses Python lists, dictionaries, and loops to recalculate clean-week baselines, seasonal stock-out rates, and category uplifts. Each result is compared to a query against the same SQLite database; mismatches are counted and reported.
4. **Review stocking risk.** `build_workbook.py` imports the exact CSV exports into `Plan` and `Focus Weeks`, creates category totals, and adds formula-driven statistics and risk measures for the focus SKUs. Coverage probability uses the normal distribution and the stated 0.80 threshold; conditional formatting highlights the two coverage bands.
5. **Read the decision record.** `docs/decision_memo.md` summarizes the category gaps, SKU top-ups, method check, and limitations. `ai_log.md` records the drafting prompt and validation process.

The workbook builder requires `openpyxl`. The analysis outputs are reproducible from the included database and scripts; no paid services or API credentials are required.

## Files

| File or folder | Purpose |
| --- | --- |
| `generate_data.py`, `zepto_festive.db`, `verify.sql` | Deterministic data source and integrity checks |
| `01_foundations.sql`–`06_index.sql` | SQL exercises and planning analysis |
| `export_csv.py`, `sku_plan.csv`, `focus_weeks.csv` | SQL-derived inputs for the next analysis stages |
| `cross_check.py`, `python_check_output.txt` | Independent calculations and captured results |
| `build_workbook.py`, `zepto_festive_demand_plan.xlsx` | Spreadsheet build script and finished risk review |
| `docs/decision_memo.md`, `ai_log.md` | Recommendations, limitations, and AI-use record |

## GitHub upload

Extract the ZIP, create a public repository with `main` as its default branch, and upload the extracted files, including the `docs` folder. Keep the database, CSV exports, and workbook together in that repository so the analysis can be reviewed as one deliverable.
