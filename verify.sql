-- Expected results from the deterministic generated database:
-- skus: 21
-- calendar_weeks: 92
-- weekly_sales: 1760
-- committed_orders: 20
-- season weeks: Festive 8, Regular 84

SELECT 'skus' AS table_name, COUNT(*) AS row_count FROM skus
UNION ALL
SELECT 'calendar_weeks', COUNT(*) FROM calendar_weeks
UNION ALL
SELECT 'weekly_sales', COUNT(*) FROM weekly_sales
UNION ALL
SELECT 'committed_orders', COUNT(*) FROM committed_orders;

SELECT season, COUNT(*) AS week_count
FROM calendar_weeks
GROUP BY season
ORDER BY season;
