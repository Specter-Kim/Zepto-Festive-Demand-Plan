-- Compare a clean 73–84 baseline with all observed actual sales in weeks 85–88.
WITH baselines AS (
    SELECT sku_id, AVG(units_sold) AS baseline
    FROM weekly_sales
    WHERE week_no BETWEEN 73 AND 84 AND stockout_days = 0
    GROUP BY sku_id
),
actuals AS (
    SELECT sku_id, AVG(units_sold) AS actual
    FROM weekly_sales
    WHERE week_no BETWEEN 85 AND 88
    GROUP BY sku_id
),
sku_gaps AS (
    SELECT s.sku_id, s.category,
           (a.actual - b.baseline) * 100.0 / b.baseline AS gap_pct
    FROM skus AS s
    JOIN baselines AS b ON b.sku_id = s.sku_id
    JOIN actuals AS a ON a.sku_id = s.sku_id
)
SELECT category, COUNT(*) AS sku_count, ROUND(AVG(gap_pct), 2) AS avg_gap_pct
FROM sku_gaps
GROUP BY category
ORDER BY category;
