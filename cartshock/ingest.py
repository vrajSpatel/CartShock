"""Download the StatCan tables and load them into DuckDB."""

import tempfile
import zipfile
from datetime import date
from pathlib import Path

import duckdb
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "cartshock.duckdb"
WDS = "https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/{}/en"
TABLES = {"raw_prices": "18100245", "raw_cpi": "18100004"}


def download(table_id, refresh=False):
    """Return the newest raw zip, downloading one if there is none yet."""
    RAW.mkdir(parents=True, exist_ok=True)
    existing = sorted(RAW.glob(f"{table_id}_*.zip"))
    if existing and not refresh:
        return existing[-1]

    reply = requests.get(WDS.format(table_id), timeout=60)
    reply.raise_for_status()
    file = requests.get(reply.json()["object"], timeout=300)
    file.raise_for_status()

    path = RAW / f"{table_id}_{date.today()}.zip"
    path.write_bytes(file.content)
    return path


def load(con, name, table_id, zip_path):
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(zip_path) as z:
            csv = z.extract(f"{table_id}.csv", tmp)
        con.execute(
            f"CREATE OR REPLACE TABLE {name} AS "
            "SELECT * FROM read_csv(?, all_varchar = true)",
            [csv],
        )


def build_database(refresh=False):
    paths = {name: download(table, refresh) for name, table in TABLES.items()}
    # the CPI file is 160 MB unzipped, so keep DuckDB small enough for a laptop
    with duckdb.connect(DB, config={"memory_limit": "1GB", "threads": 2}) as con:
        for name, table in TABLES.items():
            load(con, name, table, paths[name])
        for script in sorted((ROOT / "sql").glob("*.sql")):
            con.execute(script.read_text(encoding="utf-8"))
