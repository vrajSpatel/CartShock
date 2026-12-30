# Metrics

Written by `python run.py` on 2026-12-29. Each query runs against `data/cartshock.duckdb`.

## Data

| Metric | Value | Query |
|---|---|---|
| Raw price rows downloaded | 144,048 | `SELECT count(*) FROM raw_prices` |
| Removed: no published value | 40 | `SELECT count(*) FROM price_units WHERE price IS NULL` |
| Removed: territories (start in 2025) | 1,346 | `SELECT count(*) FROM price_units WHERE price IS NOT NULL AND geo LIKE '%,%'` |
| Removed: toiletries and detergent | 5,192 | `SELECT count(*) FROM price_units WHERE price IS NOT NULL AND geo NOT LIKE '%,%' AND product NOT IN (SELECT product FROM prices)` |
| Price records after cleaning | 137,470 | `SELECT count(*) FROM prices` |
| Records since January 2019 | 109,510 | `SELECT count(*) FROM prices WHERE month >= '2019-01-01'` |
| Grocery items | 106 | `SELECT count(DISTINCT product) FROM prices` |
| Provinces | 10 | `SELECT count(DISTINCT geo) FROM prices WHERE geo <> 'Canada'` |
| Latest price month | October 2026 | `SELECT max(month) FROM prices` |
| Latest CPI month | November 2026 | `SELECT max(month) FROM cpi` |

## Price change since January 2019

| Metric | Value | Query |
|---|---|---|
| Typical (median) item, Nova Scotia | +30.3% | `SELECT median(pct_change) FROM item_change WHERE geo = 'Nova Scotia'` |
| Typical (median) item, Canada | +28.5% | `SELECT median(pct_change) FROM item_change WHERE geo = 'Canada'` |
| Same, 2019 average vs latest 12 months, Nova Scotia | +30.2% | `SELECT median(pct_change_full_year) FROM item_change WHERE geo = 'Nova Scotia'` |
| Same, 2019 average vs latest 12 months, Canada | +29.7% | `SELECT median(pct_change_full_year) FROM item_change WHERE geo = 'Canada'` |
| Ground beef, Nova Scotia | +107% | `SELECT pct_change FROM item_change WHERE geo = 'Nova Scotia' AND item = 'Ground beef'` |
| Items cheaper than in January 2019, Nova Scotia | 8 | `SELECT count(*) FROM item_change WHERE geo = 'Nova Scotia' AND pct_change < 0` |

## Nova Scotia vs Canada, latest 12 months

| Metric | Value | Query |
|---|---|---|
| Items that cost more in Nova Scotia | 94 | `SELECT count(*) FROM ns_gap WHERE gap_pct > 0` |
| Typical (median) gap | +4.8% | `SELECT median(gap_pct) FROM ns_gap` |

## Weekly basket (15 staples)

| Metric | Value | Query |
|---|---|---|
| Nova Scotia, January 2019 | $60.75 | `SELECT cost FROM basket_cost WHERE geo = 'Nova Scotia' AND month = '2019-01-01'` |
| Nova Scotia, latest month | $80.00 | `SELECT cost FROM basket_cost WHERE geo = 'Nova Scotia' AND month = (SELECT max(month) FROM prices)` |
| Canada, January 2019 | $59.37 | `SELECT cost FROM basket_cost WHERE geo = 'Canada' AND month = '2019-01-01'` |
| Canada, latest month | $75.66 | `SELECT cost FROM basket_cost WHERE geo = 'Canada' AND month = (SELECT max(month) FROM prices)` |
| Nova Scotia, change | +32% | `SELECT 100 * (arg_max(cost, month) / arg_min(cost, month) - 1) FROM basket_cost WHERE geo = 'Nova Scotia' AND month >= '2019-01-01'` |
| Canada, change | +27% | `SELECT 100 * (arg_max(cost, month) / arg_min(cost, month) - 1) FROM basket_cost WHERE geo = 'Canada' AND month >= '2019-01-01'` |

## Groceries vs overall inflation since January 2019

| Metric | Value | Query |
|---|---|---|
| Nova Scotia, groceries CPI | +37.2% | `SELECT arg_max(groceries, month) - 100 FROM cpi_gap WHERE geo = 'Nova Scotia'` |
| Nova Scotia, overall CPI | +31.1% | `SELECT arg_max(overall, month) - 100 FROM cpi_gap WHERE geo = 'Nova Scotia'` |
| Canada, groceries CPI | +37.1% | `SELECT arg_max(groceries, month) - 100 FROM cpi_gap WHERE geo = 'Canada'` |
| Canada, overall CPI | +26.7% | `SELECT arg_max(overall, month) - 100 FROM cpi_gap WHERE geo = 'Canada'` |
| Nova Scotia, last month groceries were not ahead | November 2021 | `SELECT max(month) FROM cpi_gap WHERE geo = 'Nova Scotia' AND gap <= 0` |
| Canada, last month groceries were not ahead | October 2021 | `SELECT max(month) FROM cpi_gap WHERE geo = 'Canada' AND gap <= 0` |
