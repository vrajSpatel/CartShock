# Cart Shock

**How much more does a Nova Scotia grocery cart cost than it did in 2019?**

A week of staples went from **$60.75 to $80.00**, up 32%. The same cart went up 27% across Canada. Prices of individual items rose at about the same pace here as in the rest of the country, but 94 of 106 items cost more in Nova Scotia than the national average.

![Weekly basket cost](docs/charts/5-basket.png)

![Nova Scotia compared with Canada](docs/charts/2-ns-vs-canada.png)

## What this project is

Everyone feels that groceries got expensive. I wanted to know by how much, for which foods, and whether Nova Scotia really has it worse.

Statistics Canada publishes the average price of 110 everyday products each month for every province. This project downloads those prices, cleans them, and answers five questions:

1. Which foods went up the most and the least?
2. Is Nova Scotia more expensive than the rest of Canada?
3. Did groceries rise faster than prices in general?
4. When did prices jump, and which foods drove it?
5. What does the same weekly cart cost now?

You don't need to be technical to use the results:

- **[The one-page memo](docs/memo.md)** gives the main points and what a grocery chain could do about them.
- **[Findings](docs/findings.md)** answers each question with a chart.
- **[The Excel workbook](output/cart_shock.xlsx)** has the summary, charts and data ready for a pivot table.
- **The dashboard** lets you pick foods and provinces, or build your own cart and see what it cost in 2019 and now.

## Run it

On Windows, double-click `run.bat`. Anywhere else, or to rebuild by hand:

```
pip install -r requirements.txt
python run.py
streamlit run app.py
```

`python run.py` downloads the data and rebuilds the database, charts, workbook and [METRICS.md](METRICS.md). It is free and needs no account or key. [HOW_TO_RUN.md](HOW_TO_RUN.md) has step-by-step instructions.

## How it works

```
Statistics Canada -> data/raw -> DuckDB + sql/ -> charts, workbook, METRICS.md, dashboard
```

| Path | What it does |
|---|---|
| `sql/` | Cleaning rules and calculations |
| `cartshock/` | Download, queries, charts, workbook and metrics |
| `app.py` | Streamlit dashboard |
| `tests/` | Data checks, including a basket total added up by hand |
| `notebooks/` | First look at the data |
| `docs/` | Memo, findings, charts and [cleaning log](docs/data-cleaning-log.md) |

Built with Python, DuckDB, pandas, Matplotlib, Plotly, Streamlit and openpyxl.

## Data

- [Table 18-10-0245-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810024501): monthly average retail prices for selected products
- [Table 18-10-0004-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000401): Consumer Price Index

Contains information from Statistics Canada, used under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence).

One caution: Statistics Canada added more retailers in January 2024, so comparisons across that month are approximate. The numbers above are for October 2026.

## What I'd look at next

- Compare prices with wages, to see how many minutes of work a cart costs
- Weight the basket by what households actually buy, using the Survey of Household Spending
- Check how long farm and wholesale beef prices take to reach the shelf
