@echo off
cd /d "%~dp0"
if not exist venv (echo venv not found. Run setup.bat first. & pause & exit /b 1)
if not exist .env (echo .env not found. Run setup.bat first. & pause & exit /b 1)
set PYTHONUTF8=1
start "VividCore API" cmd /k venv\Scripts\python api.py
start "VividCore Dashboard" cmd /k "cd dashboard && npm run dev"
