import plotly.express as px
import streamlit as st

from cartshock.analysis import CANADA, NS, basket_cost, query

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

st.set_page_config(page_title="Cart Shock", page_icon=":material/shopping_cart:", layout="wide")


@st.cache_data
def load():
    prices = query("SELECT month, geo, product, price FROM prices WHERE month >= '2019-01-01' ORDER BY month")
    return prices, query("SELECT product, quantity FROM basket_items")


def then_and_now(costs, geo):
    series = costs[costs["geo"] == geo].sort_values("month")["cost"]
    return series.iloc[0], series.iloc[-1]


def price_lines(df, y, **kwargs):
    fig = px.line(df, x="month", y=y, color="geo", color_discrete_map=color_of,
                  labels={"month": "", y: "", "geo": ""}, **kwargs)
    fig.update_traces(hovertemplate="$%{y:.2f}")
    fig.update_layout(hovermode="x unified", legend=dict(orientation="h", yref="container", y=1, yanchor="top", x=0),
                      margin=dict(l=0, r=0, t=60, b=0))
    fig.update_yaxes(tickprefix="$", matches=None, showticklabels=True)
    return fig


prices, staples = load()
products = sorted(prices["product"].unique())
places = [NS, CANADA] + sorted(set(prices["geo"]) - {NS, CANADA})
color_of = {geo: COLORS[i % len(COLORS)] for i, geo in enumerate(places)}
latest = prices["month"].max()

st.title("Cart Shock")
st.write(f"What groceries cost in January 2019 and in {latest:%B %Y}, from Statistics Canada's monthly retail prices.")

compare, build = st.tabs(["Compare prices", "Build a basket"])

with compare:
    left, right = st.columns(2)
    items = left.multiselect("Items", products, default=["Ground beef, per kilogram", "Eggs, 1 dozen"],
                             max_selections=6)
    geos = right.multiselect("Provinces", places, default=[NS, CANADA], max_selections=8)

    if not items or not geos:
        st.info("Pick at least one item and one province.")
    else:
        picked = prices[prices["product"].isin(items) & prices["geo"].isin(geos)]
        rows = -(-len(items) // 2)
        fig = price_lines(picked, "price", facet_col="product", facet_col_wrap=min(2, len(items)),
                          facet_col_spacing=0.06, facet_row_spacing=0.25 / rows,
                          category_orders={"product": items, "geo": geos}, height=120 + 300 * rows)
        fig.for_each_annotation(lambda a: a.update(text=a.text.removeprefix("product="), font_size=14))
        fig.update_xaxes(showticklabels=True)
        st.plotly_chart(fig, alt="Monthly price of each chosen item by province")

        ends = picked[picked["month"].isin([prices["month"].min(), latest])]
        table = ends.pivot(index=["product", "geo"], columns="month", values="price")
        table.columns = ["Jan 2019", f"{latest:%b %Y}"]
        table["Change"] = 100 * (table.iloc[:, 1] / table.iloc[:, 0] - 1)
        st.dataframe(
            table.reset_index().rename(columns={"product": "Item", "geo": "Province"}),
            hide_index=True,
            column_config={
                "Jan 2019": st.column_config.NumberColumn(format="$%.2f"),
                f"{latest:%b %Y}": st.column_config.NumberColumn(format="$%.2f"),
                "Change": st.column_config.NumberColumn(format="%+.0f%%"),
            },
        )

with build:
    left, right = st.columns([2, 3], gap="large")
    with left:
        geo = st.selectbox("Province", places)
        st.caption("Change a quantity, delete a row, or add an item at the bottom.")
        basket = st.data_editor(
            staples, num_rows="dynamic", hide_index=True, height=460,
            column_config={
                "product": st.column_config.SelectboxColumn("Item", options=products, required=True, width="medium"),
                "quantity": st.column_config.NumberColumn("Qty", min_value=0.0, step=0.5, default=1.0, required=True),
            },
        )
    with right:
        quantities = basket.dropna().groupby("product")["quantity"].sum().to_dict()
        sold_here = set(prices.loc[prices["geo"] == geo, "product"])
        missing = sorted(set(quantities) - sold_here)
        if not quantities:
            st.info("Add an item to see what your basket costs.")
        elif missing:
            st.warning(f"Statistics Canada has no {geo} price for: {'; '.join(missing)}. Remove it to continue.")
        else:
            costs = basket_cost(prices, quantities)
            before, now = then_and_now(costs, geo)
            national = then_and_now(costs, CANADA)[1]
            with st.container(horizontal=True):
                st.metric("January 2019", f"${before:.2f}", border=True)
                st.metric(f"{latest:%B %Y}", f"${now:.2f}", border=True)
                st.metric("Change", f"{100 * (now / before - 1):+.0f}%" if before else "n/a", border=True)
                if geo != CANADA:
                    st.metric("Compared with Canada", f"{'+' if now >= national else '-'}${abs(now - national):.2f}", border=True)
            shown = costs[costs["geo"].isin([geo, CANADA])]
            st.plotly_chart(price_lines(shown, "cost", height=400, category_orders={"geo": places}),
                            alt=f"Monthly basket cost in {geo} and Canada")

st.caption(
    "Statistics Canada, table 18-10-0245-01. Retailers were added to the survey in January 2024, "
    "so compare prices across that month with care."
)
