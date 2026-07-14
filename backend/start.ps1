# Backend startup script -- run with: .\start.ps1
# Switches to this script's folder (backend), then starts uvicorn from venv.
Set-Location -Path $PSScriptRoot

Write-Host "Starting backend on http://0.0.0.0:8000 ..." -ForegroundColor Cyan
Write-Host "On a real device, connect via this PC's LAN IP. Close this window to stop." -ForegroundColor DarkGray

.\venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
