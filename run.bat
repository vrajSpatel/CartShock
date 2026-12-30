@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist .venv (
    echo Setting up, this takes a few minutes the first time...
    python -m venv .venv
)
.venv\Scripts\python -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo Could not install the packages. Check your internet connection and try again.
    pause
    exit /b 1
)

if not exist data\cartshock.duckdb (
    .venv\Scripts\python run.py
    if errorlevel 1 (
        pause
        exit /b 1
    )
)
.venv\Scripts\python -m streamlit run app.py
