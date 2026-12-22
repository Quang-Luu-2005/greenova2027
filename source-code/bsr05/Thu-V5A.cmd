@echo off
setlocal
chcp 65001 >nul
if not defined BSR05_HOME set "BSR05_HOME=D:\GREENOVA\BSR05-VietMeeting-ASR"
set "MODEL_HOME=%BSR05_HOME%"
set "PYTHONPATH=%MODEL_HOME%\src;%MODEL_HOME%\scripts"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "INPUT=%~dp0..\..\dataset\greenova\splits\test.jsonl"
if not "%~1"=="" set "INPUT=%~f1"
if not exist "%MODEL_HOME%\.cache\v5-win\Scripts\python.exe" (
    echo Khong tim thay Python trong moi truong BSR05_HOME.
    pause
    exit /b 1
)
if not exist "%INPUT%" (
    echo Can bo kiem thu cuc bo hoac keo tep am thanh vao Thu-V5A.cmd.
    pause
    exit /b 1
)
"%MODEL_HOME%\.cache\v5-win\Scripts\python.exe" -u "%MODEL_HOME%\scripts\try_v5a.py" --open-result "%INPUT%"
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
