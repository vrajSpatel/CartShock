"""Excel version of the results."""

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Font
from openpyxl.worksheet.table import Table, TableStyleInfo

from cartshock.analysis import CANADA, NS, query
from cartshock.ingest import ROOT

OUT = ROOT / "output" / "cart_shock.xlsx"


def add_table(ws, df, name, widths, formats, top=1, left=1):
    """Write a dataframe as a named Excel table."""
    for c, col in enumerate(df.columns, left):
        ws.cell(top, c, col)
        ws.column_dimensions[ws.cell(top, c).column_letter].width = widths[c - left]
    for r, row in enumerate(df.itertuples(index=False), top + 1):
        for c, value in enumerate(row, left):
            cell = ws.cell(r, c, value)
            if fmt := formats.get(df.columns[c - left]):
                cell.number_format = fmt
    start = ws.cell(top, left).coordinate
    end = ws.cell(top + len(df), left + len(df.columns) - 1).coordinate
    table = Table(displayName=name, ref=f"{start}:{end}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(table)


def summary_sheet(ws):
    ws["A1"] = "Cart Shock: grocery prices in Nova Scotia and Canada"
    ws["A1"].font = Font(size=16, bold=True)
    ws["A2"] = "Source: Statistics Canada, tables 18-10-0245-01 and 18-10-0004-01"

    basket = query(
        """
        SELECT month, max(cost) FILTER (geo = ?) AS "Nova Scotia", max(cost) FILTER (geo = ?) AS "Canada"
        FROM basket_cost WHERE month >= '2019-01-01' GROUP BY month ORDER BY month
        """, [NS, CANADA])
    basket["month"] = basket["month"].dt.date
    ws["A4"] = "Cost of the 15-item weekly basket"
    ws["A4"].font = Font(bold=True)
    add_table(ws, basket, "Basket", [34, 14, 12],
              {"month": "mmm yyyy", "Nova Scotia": "$0.00", "Canada": "$0.00"}, top=5)

    rises = query(
        """
        SELECT product, price_2019 AS "Jan 2019", price_now AS "Latest", pct_change / 100 AS "Change"
        FROM item_change WHERE geo = ? ORDER BY pct_change DESC LIMIT 10
        """, [NS])
    ws["E4"] = "Ten largest increases in Nova Scotia"
    ws["E4"].font = Font(bold=True)
    add_table(ws, rises, "Increases", [38, 11, 11, 11],
              {"Jan 2019": "$0.00", "Latest": "$0.00", "Change": "0%"}, top=5, left=5)

    line = LineChart()
    line.title = "Weekly basket cost"
    line.add_data(Reference(ws, min_col=2, max_col=3, min_row=5, max_row=5 + len(basket)), titles_from_data=True)
    line.set_categories(Reference(ws, min_col=1, min_row=6, max_row=5 + len(basket)))
    line.x_axis.number_format = "yyyy"
    line.x_axis.tickLblSkip = line.x_axis.tickMarkSkip = 12
    line.y_axis.number_format = "$0"
    line.y_axis.scaling.min = 50
    line.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6E6E6"))
    line.legend.position = "b"
    line.legend.overlay = False
    for series, color in zip(line.series, ["257DE0", "F47230"]):
        series.graphicalProperties.line.solidFill = color
        series.smooth = False

    line.y_axis.delete = False

    bar = BarChart()
    bar.type = "bar"
    bar.title = "Largest increases since January 2019"
    bar.add_data(Reference(ws, min_col=8, min_row=5, max_row=15), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=5, min_row=6, max_row=15))
    bar.x_axis.scaling.orientation = "maxMin"
    bar.y_axis.majorGridlines = None
    bar.dataLabels = DataLabelList(showVal=True, showSerName=False, showCatName=False, showLegendKey=False)
    bar.legend = None
    bar.gapWidth = 60
    bar.y_axis.delete = True
    bar.series[0].graphicalProperties.solidFill = "257DE0"

    for chart, anchor in [(line, "E18"), (bar, "E36")]:
        chart.width, chart.height = 22, 8.5
        chart.title.overlay = False
        chart.x_axis.delete = False
        ws.add_chart(chart, anchor)


def build_workbook():
    OUT.parent.mkdir(exist_ok=True)
    wb = Workbook()
    wb.active.title = "Summary"  # chart references use the sheet name
    summary_sheet(wb.active)

    yearly = query(
        """
        SELECT year(month) AS year, geo AS place, item, product, unit,
               round(avg(price), 2) AS average_price, count(*) AS months
        FROM prices GROUP BY ALL ORDER BY ALL
        """)
    ws = wb.create_sheet("Pivot data")
    add_table(ws, yearly, "PivotData", [8, 27, 28, 38, 8, 15, 9], {"average_price": "$0.00"})
    ws.freeze_panes = "A2"

    clean = query("SELECT month, geo AS place, product, size, unit, price FROM prices ORDER BY ALL")
    clean["month"] = clean["month"].dt.date
    ws = wb.create_sheet("Clean data")
    add_table(ws, clean, "CleanData", [11, 27, 38, 8, 8, 10], {"month": "yyyy-mm", "price": "$0.00"})
    ws.freeze_panes = "A2"
    wb.save(OUT)
