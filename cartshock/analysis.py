"""Queries shared by the charts, workbook and dashboard."""

import duckdb

from cartshock.ingest import DB

NS, CANADA = "Nova Scotia", "Canada"


def query(sql, params=None):
    with duckdb.connect(DB, read_only=True) as con:
        return con.execute(sql, params).df()


def movers(geo, n=10):
    """The n items that rose the most and the n that rose the least."""
    df = query("SELECT * FROM item_change WHERE geo = ? ORDER BY pct_change DESC", [geo])
    return df.head(n), df.tail(n)


def sharpest_months(geo, n=5, drivers=3):
    """Biggest monthly jumps, with the items that pushed each one up."""
    return query(
        """
        WITH top AS (
            SELECT month, pct_change FROM monthly_change
            WHERE geo = $geo AND NOT sample_changed
            ORDER BY pct_change DESC LIMIT $n
        )
        SELECT top.month, top.pct_change,
               string_agg(split_part(i.product, ',', 1) || ' +'
                          || round(100 * (exp(i.log_change / 100) - 1))::INT || '%',
                          ', ' ORDER BY i.log_change DESC) AS drivers
        FROM top
        JOIN (
            SELECT * FROM monthly_item_change WHERE geo = $geo
            QUALIFY row_number() OVER (PARTITION BY month ORDER BY log_change DESC NULLS LAST) <= $drivers
        ) i USING (month)
        GROUP BY ALL
        ORDER BY top.pct_change DESC
        """,
        {"geo": geo, "n": n, "drivers": drivers},
    )


def basket_cost(prices, quantities):
    """Monthly cost of a {product: quantity} basket, only where every item has a price."""
    chosen = prices[prices["product"].isin(list(quantities))]
    chosen = chosen.assign(cost=chosen["price"] * chosen["product"].map(quantities))
    totals = chosen.groupby(["geo", "month"])["cost"].agg(["sum", "size"])
    complete = totals[totals["size"] == len(quantities)]
    return complete["sum"].rename("cost").reset_index()
