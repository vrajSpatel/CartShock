-- Overall CPI and grocery CPI, both rebased so January 2019 = 100.
-- "Food" also covers restaurants, so groceries use "Food purchased from stores".

CREATE OR REPLACE VIEW cpi AS
WITH picked AS (
    SELECT
        CAST(REF_DATE || '-01' AS DATE) AS month,
        GEO                             AS geo,
        CASE "Products and product groups"
            WHEN 'All-items' THEN 'overall'
            ELSE 'groceries'
        END                             AS series,
        TRY_CAST(VALUE AS DOUBLE)       AS value
    FROM raw_cpi
    WHERE "Products and product groups" IN ('All-items', 'Food purchased from stores')
      AND UOM = '2002=100'
      AND REF_DATE >= '2017-01'
      AND GEO IN (SELECT DISTINCT geo FROM prices)
)
SELECT
    p.month, p.geo, p.series, p.value,
    100 * p.value / b.value AS index_2019
FROM picked p
JOIN picked b USING (geo, series)
WHERE b.month = DATE '2019-01-01'
  AND p.value IS NOT NULL;

CREATE OR REPLACE VIEW cpi_gap AS
SELECT
    month, geo,
    max(index_2019) FILTER (series = 'groceries') AS groceries,
    max(index_2019) FILTER (series = 'overall')   AS overall,
    groceries - overall                           AS gap
FROM cpi
WHERE month >= DATE '2019-01-01'
GROUP BY month, geo;
