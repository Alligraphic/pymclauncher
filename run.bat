@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "VENV_PY=.venv\Scripts\python.exe"

if exist "%VENV_PY%" goto dependencies
echo Creating Python virtual environment...
where py >nul 2>nul
if errorlevel 1 (
    python -m venv .venv
) else (
    py -3 -m venv .venv
)
if errorlevel 1 goto python_error

:dependencies
"%VENV_PY%" -c "import sys; sys.exit(sys.version_info < (3, 10) or sys.prefix == sys.base_prefix)" || goto python_error
echo Checking Python dependencies...
"%VENV_PY%" -m pip --disable-pip-version-check install -q -r requirements.txt || goto failed
"%VENV_PY%" scripts\create_dirs.py || goto failed
if /i "%~1"=="--setup" (
    echo Setup complete.
    exit /b 0
)

"%VENV_PY%" scripts\main.py
set "RESULT=%errorlevel%"
pause
exit /b %RESULT%

:python_error
echo Install Python 3.10 or newer and check that .venv uses a compatible interpreter.
:failed
echo Setup failed. See the error above.
if /i not "%~1"=="--setup" pause
exit /b 1
