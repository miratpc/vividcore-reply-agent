@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python bulunamadi. Once README'deki 1. adimi yap. & pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js bulunamadi. Once README'deki 1. adimi yap. & pause & exit /b 1)

if not exist venv python -m venv venv || (echo venv olusturulamadi. & pause & exit /b 1)
venv\Scripts\python -m pip install -r requirements.txt || (echo Python paketleri kurulamadi. & pause & exit /b 1)

pushd dashboard
call npm install || (popd & echo Dashboard paketleri kurulamadi. & pause & exit /b 1)
popd

if not exist .env (
  copy .env.example .env >nul
  echo .env olusturuldu. Simdi acilan dosyada key'leri doldurup kaydet.
  notepad .env
)
echo.
echo Kurulum tamam. Baslatmak icin: baslat.bat
pause
