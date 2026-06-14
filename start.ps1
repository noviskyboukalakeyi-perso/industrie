# Lance API FastAPI, bridge MQTT et dashboard Next.js (Windows PowerShell).
# Usage : .\start.ps1
# Arrêt   : .\stop.ps1

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$RunDir = Join-Path $Root ".run"
$LogDir = Join-Path $Root "logs"
$PidFile = Join-Path $RunDir "pids"

New-Item -ItemType Directory -Force -Path $RunDir, $LogDir | Out-Null

$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Uvicorn = Join-Path $Root ".venv\Scripts\uvicorn.exe"

if (-not (Test-Path $Python)) {
    Write-Host "[ERREUR] venv introuvable. Lance : python -m venv .venv" -ForegroundColor Red
    exit 1
}

$DbPath = Join-Path $Root "data\flipkart_inventory.sqlite"
if (-not (Test-Path $DbPath)) {
    Write-Host "[INFO] Migration SQLite..."
    & $Python (Join-Path $Root "scripts\sqlite_migration.py")
}

$NodeModules = Join-Path $Root "smart-warehouse-dashboard\node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "[INFO] npm install..."
    Push-Location (Join-Path $Root "smart-warehouse-dashboard")
    npm.cmd install
    Pop-Location
}

if (Test-Path $PidFile) {
    Write-Host "[AVERTISSEMENT] Services déjà lancés. Exécute .\stop.ps1 d'abord." -ForegroundColor Yellow
    exit 1
}

Write-Host "========================================"
Write-Host "  Démarrage Smart Warehouse"
Write-Host "========================================"

$pids = @()

Write-Host "[1/3] API FastAPI → http://127.0.0.1:8000"
$api = Start-Process -FilePath $Uvicorn `
    -ArgumentList "scripts.warehouse_api:app", "--host", "127.0.0.1", "--port", "8000", "--reload" `
    -WorkingDirectory $Root `
    -RedirectStandardOutput (Join-Path $LogDir "api.log") `
    -RedirectStandardError (Join-Path $LogDir "api.err.log") `
    -PassThru -WindowStyle Hidden
$pids += $api.Id
Start-Sleep -Seconds 2

Write-Host "[2/3] Bridge MQTT → 127.0.0.1:1883"
$bridge = Start-Process -FilePath $Python `
    -ArgumentList (Join-Path $Root "scripts\mqtt_bridge.py") `
    -WorkingDirectory $Root `
    -RedirectStandardOutput (Join-Path $LogDir "bridge.log") `
    -RedirectStandardError (Join-Path $LogDir "bridge.err.log") `
    -PassThru -WindowStyle Hidden
$pids += $bridge.Id
Start-Sleep -Seconds 1

Write-Host "[3/3] Dashboard → http://localhost:3000"
$front = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory (Join-Path $Root "smart-warehouse-dashboard") `
    -RedirectStandardOutput (Join-Path $LogDir "frontend.log") `
    -RedirectStandardError (Join-Path $LogDir "frontend.err.log") `
    -PassThru -WindowStyle Hidden
$pids += $front.Id

$pids | Out-File -FilePath $PidFile -Encoding utf8

Write-Host ""
Write-Host "Services démarrés. Logs : $LogDir"
Write-Host "  API       : http://127.0.0.1:8000/health"
Write-Host "  Dashboard : http://localhost:3000"
Write-Host ""
Write-Host "Arrêter tout : .\stop.ps1"
