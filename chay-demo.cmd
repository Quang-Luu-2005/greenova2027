@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if exist "demo\.env.home" set /p "BSR05_HOME="<"demo\.env.home"
if defined BSR05_HOME if not defined GREENOVA_DEMO_VENV if exist "%BSR05_HOME%\.cache\chunkformer\venv\Scripts\python.exe" (
    set "PY=%BSR05_HOME%\.cache\chunkformer\venv\Scripts\python.exe"
    if not defined BSR_WEB_DATA set "BSR_WEB_DATA=%BSR05_HOME%\runs\demo"
    goto launch
)
set "ENV_DIR=%LOCALAPPDATA%\Greenova\demo-py312"
if defined GREENOVA_DEMO_VENV set "ENV_DIR=%GREENOVA_DEMO_VENV%"
set "PY=%ENV_DIR%\Scripts\python.exe"
if not exist "%PY%" (
    echo Creating the demo environment with Python 3.12...
    where py >nul 2>&1
    if errorlevel 1 (
        python -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" || goto :failed
        python -m venv "%ENV_DIR%" || goto :failed
    ) else (
        py -3.12 -m venv "%ENV_DIR%" || goto :failed
    )
)
fc /b "demo\requirements.txt" "%ENV_DIR%\installed.txt" >nul 2>&1
if errorlevel 1 (
    echo Installing packages. Internet access is needed for the first run.
    "%PY%" -m pip install -r "demo\requirements.txt" || goto :failed
    copy /y "demo\requirements.txt" "%ENV_DIR%\installed.txt" >nul
)
:launch
if /i "%~1"=="--no-open" (
    "%PY%" "demo\server.py" || goto :failed
) else (
    "%PY%" "demo\server.py" --open || goto :failed
)
exit /b 0

:failed
echo Check the error above. See README.md for manual setup with Python 3.12.
pause
exit /b 1
