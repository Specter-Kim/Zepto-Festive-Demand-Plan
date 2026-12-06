-- export_csv.py reads the two queries marked below, keeping this file as the SQL source.

-- (a) One plan row per SKU with a clean current baseline and category festive uplift
-- EXPORT: sku_plan.csv
WITH pre_festive AS (
    SELECT sku_id, AVG(units_sold) AS pre_festive_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 25 AND 36 AND stockout_days = 0
    GROUP BY sku_id
),
festive AS (
    SELECT sku_id, AVG(units_sold) AS festive_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 37 AND 40 AND stockout_days = 0
    GROUP BY sku_id
),
sku_uplift AS (
    SELECT p.sku_id, f.festive_avg / p.pre_festive_avg AS uplift
    FROM pre_festive AS p
    JOIN festive AS f ON f.sku_id = p.sku_id
),
category_uplift AS (
    SELECT s.category, AVG(u.uplift) AS uplift
    FROM sku_uplift AS u
    JOIN skus AS s ON s.sku_id = u.sku_id
    GROUP BY s.category
),
current_baseline AS (
    SELECT sku_id, COUNT(*) AS clean_weeks, AVG(units_sold) AS baseline_units
    FROM weekly_sales
    WHERE week_no BETWEEN 77 AND 88 AND stockout_days = 0
    GROUP BY sku_id
)
SELECT s.sku_id, s.sku_name, s.category,
       b.clean_weeks,
       ROUND(b.baseline_units, 2) AS baseline_units,
       ROUND(cu.uplift, 4) AS category_uplift,
       ROUND(b.baseline_units * cu.uplift, 0) AS planned_weekly_units,
       co.committed_weekly_units
FROM skus AS s
JOIN current_baseline AS b ON b.sku_id = s.sku_id
JOIN category_uplift AS cu ON cu.category = s.category
JOIN committed_orders AS co ON co.sku_id = s.sku_id
ORDER BY s.sku_id;

-- (b) Clean current-baseline weeks for the eight Focus-List SKUs
-- EXPORT: focus_weeks.csv
WITH festive_totals AS (
    SELECT s.sku_id, s.sku_name, s.category, SUM(ws.units_sold) AS festive_units
    FROM weekly_sales AS ws
    JOIN skus AS s ON s.sku_id = ws.sku_id
    WHERE ws.week_no BETWEEN 37 AND 40
    GROUP BY s.sku_id, s.sku_name, s.category
),
ranked AS (
    SELECT festive_totals.*,
           ROW_NUMBER() OVER (
               PARTITION BY category ORDER BY festive_units DESC, sku_id
           ) AS category_rank
    FROM festive_totals
),
focus AS (
    SELECT sku_id FROM ranked WHERE category_rank <= 2
)
SELECT ws.week_no, s.sku_id, s.sku_name, s.category, ws.units_sold
FROM weekly_sales AS ws
JOIN skus AS s ON s.sku_id = ws.sku_id
JOIN focus AS f ON f.sku_id = s.sku_id
WHERE ws.week_no BETWEEN 77 AND 88 AND ws.stockout_days = 0
ORDER BY s.sku_id, ws.week_no;

-- (c) Deliberately unfiltered all-weeks comparison for category uplift.
-- REPORT ONLY
-- These values are lower because stock-out weeks record suppressed sales, which depresses
-- the festive average relative to the pre-festive average when those rows are included.
WITH pre_festive AS (
    SELECT sku_id, AVG(units_sold) AS pre_festive_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 25 AND 36
    GROUP BY sku_id
),
festive AS (
    SELECT sku_id, AVG(units_sold) AS festive_avg
    FROM weekly_sales
    WHERE week_no BETWEEN 37 AND 40
    GROUP BY sku_id
),
sku_uplift AS (
    SELECT p.sku_id, f.festive_avg / p.pre_festive_avg AS uplift
    FROM pre_festive AS p
    JOIN festive AS f ON f.sku_id = p.sku_id
)
SELECT s.category, ROUND(AVG(u.uplift), 4) AS category_uplift_all_weeks
FROM sku_uplift AS u
JOIN skus AS s ON s.sku_id = u.sku_id
GROUP BY s.category
ORDER BY s.category;
