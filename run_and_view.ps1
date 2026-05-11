# Automated script to run demo and open dashboard
# This ensures everything is synchronized

# Kill old processes
Write-Host "Cleaning up old processes..." -ForegroundColor Cyan
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force 2>$null
Start-Sleep -Seconds 2

# Clear Python cache
Write-Host "Clearing Python cache..." -ForegroundColor Cyan
Get-ChildItem -Recurse -Filter "__pycache__" -Directory -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force 2>$null

# Start the framework
Write-Host "`n" -ForegroundColor Green
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  STARTING DECENTRALIZED AI TRUST FRAMEWORK                 ║" -ForegroundColor Green
Write-Host "║  Wait 10-15 seconds for the server to initialize           ║" -ForegroundColor Green
Write-Host "║  Then your browser will AUTOMATICALLY open the dashboard   ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host "`n"

# Start Python in background
$pythonProcess = Start-Process -FilePath python -ArgumentList "main.py --cycles 3 --port 5000" -WindowStyle Normal -PassThru

# Wait for server to be ready
Write-Host "Waiting for server to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 12

# Open browser
Write-Host "Opening dashboard in your browser..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:5000"

Write-Host "`n✓ Dashboard opened!" -ForegroundColor Green
Write-Host "Watch the terminal window - you'll see submissions, acceptances, and rejections." -ForegroundColor Cyan
Write-Host "The dashboard will AUTO-UPDATE as data flows in!" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C in the terminal when done.`n" -ForegroundColor Yellow

# Keep script alive
while ($pythonProcess.HasExited -eq $false) {
    Start-Sleep -Seconds 1
}
