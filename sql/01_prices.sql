-- Cleaned grocery prices, one row per product, place and month.
-- See docs/data-cleaning-log.md for the reasoning behind each rule.

CREATE OR REPLACE VIEW price_parts AS
SELECT
    CAST(REF_DATE || '-01' AS DATE)                           AS month,
    GEO                                                       AS geo,
    trim(Products)                                            AS product,
    regexp_replace(trim(Products), '(, [^,]+| \(20 bags\))$', '') AS item,
    CASE
        WHEN Products LIKE 'Tea (20 bags)%' THEN '20 bags'
        ELSE regexp_extract(trim(Products), ', ([^,]+)$', 1)
    END                                                       AS size_text,
    TRY_CAST(VALUE AS DOUBLE)                                 AS price,
    UOM                                                       AS currency,
    STATUS                                                    AS status
FROM raw_prices;

CREATE OR REPLACE VIEW price_units AS
SELECT
    * EXCLUDE (size_text),
    CASE
        WHEN size_text IN ('unit', 'per kilogram') THEN 1
        ELSE CAST(regexp_extract(size_text, '^([0-9.]+)', 1) AS DOUBLE)
    END AS size,
    CASE
        WHEN size_text = 'unit'             THEN 'each'
        WHEN size_text LIKE '%dozen'        THEN 'dozen'
        WHEN size_text LIKE '%bags'         THEN 'bags'
        WHEN size_text LIKE '%kilogram%'    THEN 'kg'
        WHEN size_text LIKE '%gram%'        THEN 'g'
        WHEN size_text LIKE '%millilitre%'  THEN 'mL'
        WHEN size_text LIKE '%litre%'       THEN 'L'
    END AS unit
FROM price_parts;

CREATE OR REPLACE VIEW prices AS
SELECT month, geo, product, item, size, unit, price
FROM price_units
WHERE price IS NOT NULL
  AND coalesce(status, '') NOT IN ('..', 'x', 'F')
  -- the territories only start in September 2025
  AND geo NOT LIKE '%Yukon' AND geo NOT LIKE '%Northwest Territories'
  -- toiletries and detergent are in the table but aren't groceries
  AND item NOT IN ('Deodorant', 'Toothpaste', 'Shampoo', 'Laundry detergent');
