@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python not found. Complete step 1 in the README first. & pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js not found. Complete step 1 in the README first. & pause & exit /b 1)

if not exist venv python -m venv venv || (echo Could not create venv. & pause & exit /b 1)
venv\Scripts\python -m pip install -r requirements.txt || (echo Could not install the Python packages. & pause & exit /b 1)

pushd dashboard
call npm install || (popd & echo Could not install the dashboard packages. & pause & exit /b 1)
popd

if not exist .env (
  copy .env.example .env >nul
  echo .env created. Fill in the keys in the file that opens, then save it.
  notepad .env
)
echo.
echo Setup complete. To start the app, run start.bat
pause
