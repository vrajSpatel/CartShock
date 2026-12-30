-- Change per item since January 2019, plus a full-year comparison
-- (2019 average vs the latest 12 months) that isn't affected by season.

CREATE OR REPLACE VIEW item_change AS
WITH latest AS (SELECT max(month) AS month FROM prices)
SELECT
    p.geo, p.product, p.item,
    max(price) FILTER (p.month = DATE '2019-01-01')  AS price_2019,
    max(price) FILTER (p.month = latest.month)       AS price_now,
    100 * (price_now / price_2019 - 1)               AS pct_change,
    100 * (avg(price) FILTER (p.month > latest.month - INTERVAL 12 MONTH)
         / avg(price) FILTER (year(p.month) = 2019) - 1) AS pct_change_full_year
FROM prices p, latest
GROUP BY p.geo, p.product, p.item;

-- Nova Scotia against the national average over the latest 12 months.
CREATE OR REPLACE VIEW ns_gap AS
WITH recent AS (
    SELECT geo, product, avg(price) AS price
    FROM prices
    WHERE month > (SELECT max(month) FROM prices) - INTERVAL 12 MONTH
    GROUP BY geo, product
)
SELECT
    ns.product, ns.price AS ns_price, ca.price AS canada_price,
    100 * (ns.price / ca.price - 1) AS gap_pct
FROM recent ns
JOIN recent ca USING (product)
WHERE ns.geo = 'Nova Scotia' AND ca.geo = 'Canada';

-- Month-over-month change per item.
CREATE OR REPLACE VIEW monthly_item_change AS
SELECT
    geo, product, month, price,
    100 * ln(price / lag(price) OVER (PARTITION BY geo, product ORDER BY month)) AS log_change
FROM prices;

-- Typical (geometric mean) change across all items each month.
-- StatCan added retailers in January 2024, so that month isn't a real price move.
CREATE OR REPLACE VIEW monthly_change AS
SELECT
    geo, month,
    100 * (exp(avg(log_change) / 100) - 1) AS pct_change,
    month = DATE '2024-01-01'              AS sample_changed
FROM monthly_item_change
WHERE log_change IS NOT NULL AND month >= DATE '2019-02-01'
GROUP BY geo, month;
