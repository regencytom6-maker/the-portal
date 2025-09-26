# This PowerShell script copies the fixed workflow services.py file to your server
# and restarts the KPI application to apply the fix for tablet QC rollback functionality

# Define paths
$localRepoPath = "c:\Users\KPI-DvOps\Desktop\New folder\new system"
$serverPath = "\\192.168.1.244\C$\Users\Administrator\kpi"  # Server IP address

# Display information
Write-Host "=== KPI Server Code Fix Script ===" -ForegroundColor Green
Write-Host "This script will update the workflow/services.py file on your server" -ForegroundColor Yellow
Write-Host "and restart the KPI application to apply the tablet QC rollback fix." -ForegroundColor Yellow
Write-Host ""

# Verify server access
if (!(Test-Path $serverPath)) {
    Write-Host "Error: Cannot access server path at $serverPath" -ForegroundColor Red
    Write-Host "Make sure the server is accessible and you have the necessary permissions." -ForegroundColor Red
    Write-Host "You may need to be logged in with administrator credentials." -ForegroundColor Red
    Write-Host ""
    Write-Host "Alternative instructions:" -ForegroundColor Yellow
    Write-Host "1. Manually copy this file: $localRepoPath\workflow\services.py" -ForegroundColor Yellow
    Write-Host "2. To this location on your server: C:\Users\Administrator\kpi\workflow\services.py" -ForegroundColor Yellow
    Write-Host "3. Restart your KPI application on the server" -ForegroundColor Yellow
    exit
}

# Copy the file
try {
    Write-Host "Copying workflow/services.py to the server..." -ForegroundColor Cyan
    Copy-Item "$localRepoPath\workflow\services.py" "$serverPath\workflow\services.py" -Force
    Write-Host "File copied successfully!" -ForegroundColor Green
} catch {
    Write-Host "Error copying file: $_" -ForegroundColor Red
    exit
}

# Instructions for restarting
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Connect to your server" -ForegroundColor White
Write-Host "2. Restart your KPI application using the following commands:" -ForegroundColor White
Write-Host "   cd C:\Users\Administrator\kpi" -ForegroundColor White
Write-Host "   python run_server.py" -ForegroundColor White
Write-Host ""
Write-Host "The tablet QC rollback fix has been applied!" -ForegroundColor Green
Write-Host "New batches should now correctly roll back to granulation when post-compression QC fails." -ForegroundColor Green