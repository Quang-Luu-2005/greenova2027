@echo off
cd /d "%~dp0"
title Bien ban hop - dong cua so nay de tat
echo Dang mo http://localhost:8790
set "PY=.cache\v5-win\Scripts\python.exe"
if exist ".cache\chunkformer\venv\Scripts\python.exe" set "PY=.cache\chunkformer\venv\Scripts\python.exe"
"%PY%" -X utf8 web\server.py --open
pause
