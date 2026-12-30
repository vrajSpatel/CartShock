"""Static charts for the README, findings and memo."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

from cartshock.analysis import CANADA, NS, movers, query, sharpest_months
from cartshock.ingest import ROOT

OUT = ROOT / "docs" / "charts"
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#008a17"
INK, MUTED, GRID, LIGHT = "#191919", "#666666", "#e6e6e6", "#b9c3cf"
SAMPLE_CHANGE = pd.Timestamp("2024-01-01")

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
    "axes.titlelocation": "left",
    "axes.titlesize": 12,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "lines.linewidth": 2,
    "savefig.dpi": 150,
    "text.parse_math": False,
})


def save(fig, name, title, subtitle):
    inches = fig.get_figheight()
    fig.text(0.01, 1 - 0.12 / inches, title, ha="left", va="top", fontsize=16, fontweight="bold")
    fig.text(0.01, 1 - 0.52 / inches, subtitle, ha="left", va="top", color=MUTED)
    fig.text(0.01, 0.01, "Source: Statistics Canada, tables 18-10-0245-01 and 18-10-0004-01",
             fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1 - 0.85 / inches))
    fig.savefig(OUT / name)
    plt.close(fig)


def label_bars(ax, bars, values):
    texts = [f"{v:+.0f}%" if abs(v) >= 0.5 else "0%" for v in values]
    ax.bar_label(bars, texts, padding=4, fontsize=10, color=INK)
    ax.use_sticky_edges = False
    ax.margins(x=0.15, y=0.02)
    ax.xaxis.set_visible(False)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.axvline(0, color=MUTED, linewidth=0.8)


def movers_chart():
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    for col, (geo, color) in enumerate([(NS, BLUE), (CANADA, ORANGE)]):
        most, least = movers(geo)
        for row, (df, heading) in enumerate([(most, "rose the most"), (least, "rose the least")]):
            ax = axes[row, col]
            df = df.sort_values("pct_change")
            bars = ax.barh(df["product"], df["pct_change"], color=color, height=0.6)
            ax.set_title(f"{geo}: {heading}")
            label_bars(ax, bars, df["pct_change"])
    latest = query("SELECT max(month) m FROM prices")["m"][0]
    save(fig, "1-movers.png", "Meat rose the most; fresh vegetables rose the least",
         f"Change in average price, January 2019 to {latest:%B %Y}")


def gap_chart():
    df = query("SELECT * FROM ns_gap ORDER BY gap_pct")
    shown = pd.concat([df.head(12), df.tail(15)])
    fig, ax = plt.subplots(figsize=(11, 9.5))
    colors = [BLUE if gap > 0 else ORANGE for gap in shown["gap_pct"]]
    bars = ax.barh(shown["product"], shown["gap_pct"], color=colors, height=0.6)
    label_bars(ax, bars, shown["gap_pct"])
    ax.axhline(11.5, color=GRID, linewidth=1)
    higher = (df["gap_pct"] > 0).sum()
    save(fig, "2-ns-vs-canada.png", f"{higher} of {len(df)} items cost more in Nova Scotia",
         "Nova Scotia price vs the national average, latest 12 months. "
         "The 15 largest gaps (blue) and 12 smallest.")


def cpi_chart():
    df = query("SELECT * FROM cpi_gap WHERE geo IN (?, ?) ORDER BY month", [NS, CANADA])
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.8), sharey=True)
    for ax, geo in zip(axes, [NS, CANADA]):
        part = df[df["geo"] == geo]
        last = part.iloc[-1]
        for col, color, name in [("groceries", GREEN, "Groceries"), ("overall", MUTED, "All prices")]:
            ax.plot(part["month"], part[col], color=color)
            ax.annotate(f"{name} {last[col]:.0f}", (last["month"], last[col]),
                        xytext=(6, 0), textcoords="offset points", va="center")
        ax.fill_between(part["month"], part["overall"], part["groceries"], color=GREEN, alpha=0.1)
        ax.set_title(geo)
        ax.grid(axis="y")
        ax.margins(x=0.02)
        ax.set_xlim(right=last["month"] + pd.DateOffset(months=24))
        ax.set_xticks(pd.date_range("2019", last["month"], freq="YS"))
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    save(fig, "3-groceries-vs-inflation.png", "Grocery prices pulled ahead of inflation in late 2021",
         "Consumer Price Index, January 2019 = 100")


def jumps_chart():
    df = query("SELECT * FROM monthly_change WHERE geo = ? ORDER BY month", [NS])
    top = sharpest_months(NS)
    fig, ax = plt.subplots(figsize=(13, 5.8))
    colors = [BLUE if m in set(top["month"]) else LIGHT for m in df["month"]]
    ax.bar(df["month"], df["pct_change"], width=22, color=colors)
    for row in top.itertuples():
        ax.annotate(f"{row.month:%b %Y}\n{row.pct_change:+.1f}%", (row.month, row.pct_change),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10)
    low = df.loc[df["month"] == SAMPLE_CHANGE, "pct_change"].iloc[0]
    ax.annotate("Jan 2024: StatCan added retailers,\nso not a like-for-like change", (SAMPLE_CHANGE, low),
                xytext=(-6, -6), textcoords="offset points", ha="left", va="top",
                fontsize=10, color=MUTED)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.grid(axis="y")
    ax.margins(y=0.18)
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    save(fig, "4-monthly-jumps.png", "The sharpest monthly jumps in Nova Scotia",
         "Typical month-over-month change across all grocery items; five largest highlighted")


def basket_chart():
    df = query("SELECT * FROM basket_cost WHERE geo IN (?, ?) AND month >= '2019-01-01' ORDER BY month",
               [NS, CANADA])
    fig, ax = plt.subplots(figsize=(13, 5.8))
    for geo, color in [(NS, BLUE), (CANADA, ORANGE)]:
        part = df[df["geo"] == geo]
        first, last = part.iloc[0], part.iloc[-1]
        ax.plot(part["month"], part["cost"], color=color, label=geo)
        ax.annotate(f"{geo} ${last['cost']:.2f}", (last["month"], last["cost"]),
                    xytext=(8, 0), textcoords="offset points", va="center")
        ax.annotate(f"${first['cost']:.2f}", (first["month"], first["cost"]),
                    xytext=(-6, 6 if geo == NS else -6), textcoords="offset points",
                    ha="right", va="center")
    ax.axvline(SAMPLE_CHANGE, color=MUTED, linewidth=1, linestyle=(0, (6, 4)))
    ax.text(SAMPLE_CHANGE, 57, "  StatCan adds retailers", color=MUTED, fontsize=10)
    ax.set_xlim(pd.Timestamp("2018-08-01"), df["month"].max() + pd.DateOffset(months=15))
    ax.set_xticks(pd.date_range("2019", df["month"].max(), freq="YS"))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ax.yaxis.set_major_formatter("${x:.0f}")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left")
    ns = df[df["geo"] == NS]["cost"]
    save(fig, "5-basket.png", f"A week of staples went from ${ns.iloc[0]:.0f} to ${ns.iloc[-1]:.0f} in Nova Scotia",
         "Monthly cost of the same 15-item basket")


def build_charts():
    OUT.mkdir(parents=True, exist_ok=True)
    movers_chart()
    gap_chart()
    cpi_chart()
    jumps_chart()
    basket_chart()
