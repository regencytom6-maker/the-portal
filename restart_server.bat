@echo off
REM Restart Django Server Script
echo Stopping any running Django servers...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2 /nobreak

echo Starting Django server...
cd "new system"
py manage.py runserver