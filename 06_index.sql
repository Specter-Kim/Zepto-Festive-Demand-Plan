-- Before index:
-- (2, 0, 0, 'SCAN weekly_sales')
EXPLAIN QUERY PLAN
SELECT * FROM weekly_sales WHERE sku_id = 13;

CREATE INDEX idx_ws_sku ON weekly_sales(sku_id);

-- After index:
-- (3, 0, 0, 'SEARCH weekly_sales USING INDEX idx_ws_sku (sku_id=?)')
-- sku_id is useful as an index because it selectively retrieves one SKU's rows from the
-- many weekly_sales records; the index avoids scanning the full table for that lookup.
EXPLAIN QUERY PLAN
SELECT * FROM weekly_sales WHERE sku_id = 13;
