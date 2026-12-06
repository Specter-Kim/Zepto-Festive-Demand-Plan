import sqlite3

def fetch_rows(sql):
    conn = sqlite3.connect("zepto_festive.db")
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(sql).fetchall()]
    conn.close()
    return rows

# ---- write your code below this line ----
rows = fetch_rows("""
SELECT w.week_no, w.sku_id, s.category, w.units_sold, w.stockout_days, c.season
FROM weekly_sales w
JOIN skus s ON w.sku_id = s.sku_id
JOIN calendar_weeks c ON w.week_no = c.week_no
""")


def clean_values(rows, sku_id, first_week, last_week):
    return [
        row["units_sold"] for row in rows
        if row["sku_id"] == sku_id
        and first_week <= row["week_no"] <= last_week
        and row["stockout_days"] == 0
    ]


def mean_of(values):
    return sum(values) / len(values) if values else None


sku_ids = []
sku_categories = {}
for row in rows:
    if row["sku_id"] not in sku_categories:
        sku_ids.append(row["sku_id"])
        sku_categories[row["sku_id"]] = row["category"]

sql_baselines = fetch_rows("""
SELECT sku_id, ROUND(AVG(units_sold), 2) AS b
FROM weekly_sales
WHERE week_no BETWEEN 77 AND 88 AND stockout_days = 0
GROUP BY sku_id
""")
sql_baseline_by_sku = {row["sku_id"]: row["b"] for row in sql_baselines}
failures = 0
lines = []
for sku_id in sku_ids:
    values = clean_values(rows, sku_id, 77, 88)
    baseline = round(mean_of(values), 2)
    sql_baseline = sql_baseline_by_sku[sku_id]
    if baseline == sql_baseline:
        result = "OK"
    else:
        failures += 1
        result = "MISMATCH"
    lines.append(
        f"SKU {sku_id} | clean weeks {len(values)} | baseline {baseline:.2f} "
        f"| SQL {sql_baseline:.2f} | {result}"
    )

season_totals = {}
season_affected = {}
for row in rows:
    season = row["season"]
    season_totals[season] = season_totals.get(season, 0) + 1
    if row["stockout_days"] > 0:
        season_affected[season] = season_affected.get(season, 0) + 1
sql_incidence = {
    row["season"]: row["incidence_pct"]
    for row in fetch_rows("""
    WITH totals AS (
        SELECT c.season, COUNT(*) AS sku_weeks
        FROM weekly_sales ws JOIN calendar_weeks c ON c.week_no = ws.week_no
        GROUP BY c.season
    ),
    affected AS (
        SELECT c.season, COUNT(*) AS affected_sku_weeks
        FROM weekly_sales ws JOIN calendar_weeks c ON c.week_no = ws.week_no
        WHERE ws.stockout_days > 0
        GROUP BY c.season
    )
    SELECT t.season,
           ROUND(COALESCE(a.affected_sku_weeks, 0) * 100.0 / t.sku_weeks, 2) AS incidence_pct
    FROM totals t LEFT JOIN affected a ON a.season = t.season
    """)
}
for season in sorted(season_totals):
    incidence = round(season_affected.get(season, 0) * 100.0 / season_totals[season], 2)
    if incidence != sql_incidence[season]:
        failures += 1
    lines.append(f"{season} | stock-out incidence {incidence:.2f}%")

category_sku_uplifts = {}
for sku_id in sku_ids:
    pre_values = clean_values(rows, sku_id, 25, 36)
    festive_values = clean_values(rows, sku_id, 37, 40)
    if pre_values and festive_values:
        uplift = mean_of(festive_values) / mean_of(pre_values)
        category = sku_categories[sku_id]
        category_sku_uplifts.setdefault(category, []).append(uplift)
python_uplifts = {
    category: mean_of(values)
    for category, values in category_sku_uplifts.items()
}
sql_uplifts = {
    row["category"]: row["u"]
    for row in fetch_rows("""
    WITH bp AS (
        SELECT sku_id, AVG(units_sold) AS a FROM weekly_sales
        WHERE week_no BETWEEN 25 AND 36 AND stockout_days = 0 GROUP BY sku_id
    ),
    fp AS (
        SELECT sku_id, AVG(units_sold) AS a FROM weekly_sales
        WHERE week_no BETWEEN 37 AND 40 AND stockout_days = 0 GROUP BY sku_id
    )
    SELECT s.category, AVG(fp.a / bp.a) AS u
    FROM skus s JOIN bp ON s.sku_id = bp.sku_id
    JOIN fp ON s.sku_id = fp.sku_id
    GROUP BY s.category
    """)
}
for category in sorted(python_uplifts):
    py_uplift = python_uplifts[category]
    sql_uplift = sql_uplifts[category]
    if abs(py_uplift - sql_uplift) >= 0.0001:
        failures += 1
        result = "MISMATCH"
    else:
        result = "OK"
    lines.append(f"{category} | uplift {py_uplift:.4f} | SQL {sql_uplift:.4f} | {result}")

lines.append("ALL CHECKS PASSED" if failures == 0 else f"CHECKS FAILED: {failures}")
print("\n".join(lines))
