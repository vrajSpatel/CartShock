"""Rebuild everything: database, charts, workbook and METRICS.md."""

import argparse

from cartshock.charts import build_charts
from cartshock.ingest import build_database
from cartshock.metrics import write_metrics
from cartshock.workbook import build_workbook

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--refresh", action="store_true", help="download the latest StatCan data first")
args = parser.parse_args()

for label, step in [
    ("Loading StatCan data", lambda: build_database(args.refresh)),
    ("Drawing charts", build_charts),
    ("Writing Excel workbook", build_workbook),
    ("Writing METRICS.md", write_metrics),
]:
    print(label, "...", flush=True)
    step()
print("Done. Start the dashboard with: streamlit run app.py")
