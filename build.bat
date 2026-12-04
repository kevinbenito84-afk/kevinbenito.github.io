@echo off
cd /d "%~dp0"
python -m pip install markdown --quiet
python build.py
start "" "docs\index.html"
pause
