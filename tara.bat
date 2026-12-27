@echo off
cd /d "%~dp0"
if not exist venv (echo Once kur.bat calistir. & pause & exit /b 1)
set PYTHONUTF8=1
venv\Scripts\python scraper.py
pause
