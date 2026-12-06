-- (a) WHERE: SKUs in Pooja & Decor
SELECT * FROM skus
WHERE category = 'Pooja & Decor';

-- (b) DISTINCT: category list
SELECT DISTINCT category
FROM skus
ORDER BY category;

-- (c) ORDER BY + LIMIT: three highest-priced SKUs
SELECT sku_id, sku_name, unit_price_inr
FROM skus
ORDER BY unit_price_inr DESC
LIMIT 3;

-- (d) IN: Sweets & Mithai or Pooja & Decor
SELECT sku_id, sku_name, category
FROM skus
WHERE category IN ('Sweets & Mithai', 'Pooja & Decor');

-- (e) BETWEEN: prices from 100 to 300 INR inclusive
SELECT sku_id, sku_name, unit_price_inr
FROM skus
WHERE unit_price_inr BETWEEN 100 AND 300;

-- (f) LIKE: names containing Box
SELECT sku_id, sku_name
FROM skus
WHERE sku_name LIKE '%Box%';

-- (g) IS NULL: unconfirmed lead times
SELECT sku_id, sku_name, lead_time_days
FROM skus
WHERE lead_time_days IS NULL;

-- (h) Aliased temporary column: 18% tax amount
SELECT sku_name, unit_price_inr,
       ROUND(unit_price_inr * 0.18, 2) AS tax_amount
FROM skus;
