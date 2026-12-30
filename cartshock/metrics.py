"""Write METRICS.md: every headline number with the query behind it."""

from datetime import date

from cartshock.analysis import query
from cartshock.ingest import ROOT

METRICS = {
    "Data": [
        ("Raw price rows downloaded", "{:,.0f}", "SELECT count(*) FROM raw_prices"),
        ("Removed: no published value", "{:,.0f}", "SELECT count(*) FROM price_units WHERE price IS NULL"),
        ("Removed: territories (start in 2025)", "{:,.0f}",
         "SELECT count(*) FROM price_units WHERE price IS NOT NULL AND geo LIKE '%,%'"),
        ("Removed: toiletries and detergent", "{:,.0f}",
         "SELECT count(*) FROM price_units WHERE price IS NOT NULL AND geo NOT LIKE '%,%' "
         "AND product NOT IN (SELECT product FROM prices)"),
        ("Price records after cleaning", "{:,.0f}", "SELECT count(*) FROM prices"),
        ("Records since January 2019", "{:,.0f}", "SELECT count(*) FROM prices WHERE month >= '2019-01-01'"),
        ("Grocery items", "{:.0f}", "SELECT count(DISTINCT product) FROM prices"),
        ("Provinces", "{:.0f}", "SELECT count(DISTINCT geo) FROM prices WHERE geo <> 'Canada'"),
        ("Latest price month", "{:%B %Y}", "SELECT max(month) FROM prices"),
        ("Latest CPI month", "{:%B %Y}", "SELECT max(month) FROM cpi"),
    ],
    "Price change since January 2019": [
        ("Typical (median) item, Nova Scotia", "{:+.1f}%",
         "SELECT median(pct_change) FROM item_change WHERE geo = 'Nova Scotia'"),
        ("Typical (median) item, Canada", "{:+.1f}%",
         "SELECT median(pct_change) FROM item_change WHERE geo = 'Canada'"),
        ("Same, 2019 average vs latest 12 months, Nova Scotia", "{:+.1f}%",
         "SELECT median(pct_change_full_year) FROM item_change WHERE geo = 'Nova Scotia'"),
        ("Same, 2019 average vs latest 12 months, Canada", "{:+.1f}%",
         "SELECT median(pct_change_full_year) FROM item_change WHERE geo = 'Canada'"),
        ("Ground beef, Nova Scotia", "{:+.0f}%",
         "SELECT pct_change FROM item_change WHERE geo = 'Nova Scotia' AND item = 'Ground beef'"),
        ("Items cheaper than in January 2019, Nova Scotia", "{:.0f}",
         "SELECT count(*) FROM item_change WHERE geo = 'Nova Scotia' AND pct_change < 0"),
    ],
    "Nova Scotia vs Canada, latest 12 months": [
        ("Items that cost more in Nova Scotia", "{:.0f}", "SELECT count(*) FROM ns_gap WHERE gap_pct > 0"),
        ("Typical (median) gap", "{:+.1f}%", "SELECT median(gap_pct) FROM ns_gap"),
    ],
    "Weekly basket (15 staples)": [
        (f"{geo}, {label}", "${:.2f}",
         f"SELECT cost FROM basket_cost WHERE geo = '{geo}' AND month = {month}")
        for geo in ("Nova Scotia", "Canada")
        for label, month in (("January 2019", "'2019-01-01'"),
                             ("latest month", "(SELECT max(month) FROM prices)"))
    ] + [
        (f"{geo}, change", "{:+.0f}%",
         "SELECT 100 * (arg_max(cost, month) / arg_min(cost, month) - 1) FROM basket_cost "
         f"WHERE geo = '{geo}' AND month >= '2019-01-01'")
        for geo in ("Nova Scotia", "Canada")
    ],
    "Groceries vs overall inflation since January 2019": [
        (f"{geo}, {series} CPI", "{:+.1f}%",
         f"SELECT arg_max({series}, month) - 100 FROM cpi_gap WHERE geo = '{geo}'")
        for geo in ("Nova Scotia", "Canada")
        for series in ("groceries", "overall")
    ] + [
        (f"{geo}, last month groceries were not ahead", "{:%B %Y}",
         f"SELECT max(month) FROM cpi_gap WHERE geo = '{geo}' AND gap <= 0")
        for geo in ("Nova Scotia", "Canada")
    ],
}


def write_metrics():
    lines = [
        "# Metrics",
        "",
        f"Written by `python run.py` on {date.today()}. "
        "Each query runs against `data/cartshock.duckdb`.",
    ]
    for section, rows in METRICS.items():
        lines += ["", f"## {section}", "", "| Metric | Value | Query |", "|---|---|---|"]
        for label, fmt, sql in rows:
            value = query(sql).iloc[0, 0]
            lines.append(f"| {label} | {fmt.format(value)} | `{sql}` |")
    (ROOT / "METRICS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
