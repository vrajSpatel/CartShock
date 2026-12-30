# How to run Cart Shock

You need Python 3.11 or newer, an internet connection for the first run, and about 1 GB of free disk space. Everything is free. There are no accounts or keys.

## Windows, the easy way

1. Install Python from [python.org](https://www.python.org/downloads/) and tick **Add Python to PATH**.
2. Download this project (**Code > Download ZIP** on GitHub) and unzip it.
3. Double-click `run.bat`.

The first run installs the packages, downloads the data and builds everything, which takes a few minutes. The dashboard then opens in your browser at http://localhost:8501. Later runs go straight to the dashboard.

To stop it, close the black window.

## By hand (Windows, Mac or Linux)

```
git clone https://github.com/vrajSpatel/CartShock.git
cd CartShock
python -m venv .venv
```

Turn on the environment with `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on Mac and Linux, then:

```
pip install -r requirements.txt
python run.py
streamlit run app.py
```

## Other commands

| Command | What it does |
|---|---|
| `python run.py --refresh` | Downloads the newest data and rebuilds everything |
| `python -m pytest` | Runs the data checks (run `python run.py` first) |

The notebook needs `pip install notebook` as well.

Refreshing updates the charts, workbook and METRICS.md. The numbers written in the README, findings and memo are for October 2026 and need editing by hand.

## Free up space

Delete the `.venv` and `data` folders. `run.bat` creates them again the next time.

## If something goes wrong

- **Python was not found**: reinstall Python with **Add Python to PATH** ticked.
- **Download failed**: check your connection and run it again. Statistics Canada is sometimes down for maintenance.
- **Port 8501 is already in use**: Streamlit picks the next free port. Use the address it prints.
- **File is locked**: close the dashboard and the Excel workbook before running `python run.py`.
