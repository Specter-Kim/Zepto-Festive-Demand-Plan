-- (a) Inner join, category totals, and HAVING filter
SELECT s.category,
       SUM(ws.units_sold) AS total_units,
       SUM(ws.stockout_days) AS total_stockout_days
FROM weekly_sales AS ws
INNER JOIN skus AS s ON s.sku_id = ws.sku_id
GROUP BY s.category
HAVING SUM(ws.units_sold) > 300000
ORDER BY total_units DESC;

-- (b) Left join counts the joined table's week number, preserving no-history SKUs
SELECT s.sku_id, s.sku_name, COUNT(ws.week_no) AS sku_weeks
FROM skus AS s
LEFT JOIN weekly_sales AS ws ON ws.sku_id = s.sku_id
GROUP BY s.sku_id, s.sku_name
ORDER BY sku_weeks ASC, s.sku_id;

-- (c) Stock-out incidence by season: separate totals and affected counts
WITH totals AS (
    SELECT c.season, COUNT(*) AS sku_weeks
    FROM weekly_sales AS ws
    JOIN calendar_weeks AS c ON c.week_no = ws.week_no
    GROUP BY c.season
),
affected AS (
    SELECT c.season, COUNT(*) AS affected_sku_weeks
    FROM weekly_sales AS ws
    JOIN calendar_weeks AS c ON c.week_no = ws.week_no
    WHERE ws.stockout_days > 0
    GROUP BY c.season
)
SELECT t.season, t.sku_weeks, COALESCE(a.affected_sku_weeks, 0) AS affected_sku_weeks,
       ROUND(COALESCE(a.affected_sku_weeks, 0) * 100.0 / t.sku_weeks, 2) AS incidence_pct
FROM totals AS t
LEFT JOIN affected AS a ON a.season = t.season
ORDER BY t.season;
