@echo off
cd /d "%~dp0"

REM Activate the virtual environment
call .venv\Scripts\activate.bat

REM Run the Python script
python scripts\main.py

REM Keep the window open after execution
pause