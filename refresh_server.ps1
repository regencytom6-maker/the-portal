# Server Refresh Script
# This script helps clear caches and restart the server
# Run this on the server to ensure changes take effect

Write-Host "Stopping current waitress server processes..." -ForegroundColor Yellow
# Stop any running waitress processes (adjust if using a different process name)
Get-Process | Where-Object {$_.ProcessName -like "*waitress*" -or $_.ProcessName -like "*python*" -and $_.CommandLine -like "*waitress-serve*"} | Stop-Process -Force

Write-Host "Clearing Django cache..." -ForegroundColor Yellow
# Navigate to project directory - adjust path if needed
cd C:\Users\Administrator\kpi

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Clear Django cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"

Write-Host "Collecting static files..." -ForegroundColor Yellow
# Collect static files to ensure any front-end changes are applied
python manage.py collectstatic --noinput

Write-Host "Validating database consistency..." -ForegroundColor Yellow
# Check for any database issues
python manage.py check

Write-Host "Restarting server..." -ForegroundColor Yellow
# Start the server again
waitress-serve --host=0.0.0.0 --port=8000 kampala_pharma.wsgi:application

Write-Host "Server restarted successfully!" -ForegroundColor Green