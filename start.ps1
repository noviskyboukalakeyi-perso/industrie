# Lance API FastAPI, la base MongoDB et le dashboard Next.js.
# Usage : .\start.ps1
# Arrêt : .\stop.ps1

$Root = $PSScriptRoot
$RunDir = Join-Path $Root ".run"
$LogDir = Join-Path $Root "logs"
$PidFile = Join-Path $RunDir "pids"

New-Item -ItemType Directory -Force -Path $RunDir, $LogDir | Out-Null

$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Uvicorn = Join-Path $Root ".venv\Scripts\uvicorn.exe"

# 1. Gestion de l'environnement virtuel Python
if (-not (Test-Path $Python)) {
    Write-Host "[INFO] Environnement virtuel (.venv) introuvable. Création en cours..." -ForegroundColor Cyan
    if (Get-Command "python" -ErrorAction SilentlyContinue) {
        python -m venv .venv
        if (-not (Test-Path $Python)) {
            Write-Host "[ERREUR] Échec de la création de l'environnement virtuel .venv." -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "[ERREUR] Python est introuvable sur le système. Veuillez l'installer." -ForegroundColor Red
        exit 1
    }
}

# 2. Installation/Mise à jour des dépendances Python
Write-Host "[INFO] Vérification et installation des dépendances Python (pip)..." -ForegroundColor Cyan
& $Python -m pip install --upgrade pip | Out-Null
& $Python -m pip install -r (Join-Path $Root "requirements.txt") | Out-Null

# 3. Assurer que MongoDB est démarré sous Docker
if (Get-Command "docker" -ErrorAction SilentlyContinue) {
    # Vérifier si Docker Daemon tourne
    docker ps > $null 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[AVERTISSEMENT] Le daemon Docker ne semble pas démarré. Veuillez lancer Docker Desktop." -ForegroundColor Yellow
    } else {
        if (docker ps -a --format '{{.Names}}' | Select-String -Pattern "^smart-warehouse-mongo$") {
            if (-not (docker ps --format '{{.Names}}' | Select-String -Pattern "^smart-warehouse-mongo$")) {
                Write-Host "[INFO] Démarrage du conteneur MongoDB existant..." -ForegroundColor Cyan
                docker start smart-warehouse-mongo | Out-Null
            }
        } else {
            Write-Host "[INFO] Lancement d'un nouveau conteneur MongoDB..." -ForegroundColor Cyan
            docker run -d --name smart-warehouse-mongo -p 27017:27017 mongo:latest | Out-Null
        }
        # Pause pour laisser MongoDB démarrer
        Start-Sleep -Seconds 3
    }
} else {
    Write-Host "[AVERTISSEMENT] Docker non détecté. Assurez-vous que MongoDB tourne localement sur le port 27017." -ForegroundColor Yellow
}

# 4. Migration de la base MongoDB
Write-Host "[INFO] Migration des données vers MongoDB..." -ForegroundColor Cyan
& $Python (Join-Path $Root "scripts\mongo_migration.py")
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERREUR] La migration MongoDB a échoué. Vérifiez que MongoDB tourne correctement." -ForegroundColor Red
    exit 1
}

# 5. Dépendances Node.js
$NodeModules = Join-Path $Root "smart-warehouse-dashboard\node_modules"
if (-not (Test-Path $NodeModules)) {
    Write-Host "[INFO] Installation des dépendances du Dashboard (npm install)..." -ForegroundColor Cyan
    Push-Location (Join-Path $Root "smart-warehouse-dashboard")
    npm.cmd install
    Pop-Location
}

# 6. Arrêt des services s'ils tournent déjà
if (Test-Path $PidFile) {
    Write-Host "[INFO] Nettoyage des services précédents en cours..." -ForegroundColor Yellow
    & (Join-Path $Root "stop.ps1")
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "  Démarrage des Services Smart Warehouse" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

$pids = @()

# Lancement API FastAPI dans une nouvelle fenêtre visible
Write-Host "[1/2] Lancement de l'API FastAPI (Fenêtre séparée)..." -ForegroundColor Cyan
$api = Start-Process -FilePath $Uvicorn `
    -ArgumentList "scripts.warehouse_api:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $Root `
    -PassThru
$pids += $api.Id
Start-Sleep -Seconds 2

# Lancement Next.js dans une nouvelle fenêtre visible
Write-Host "[2/2] Lancement du Dashboard Next.js (Fenêtre séparée)..." -ForegroundColor Cyan
$front = Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory (Join-Path $Root "smart-warehouse-dashboard") `
    -PassThru
$pids += $front.Id

# Enregistrer les PIDs
$pids | Out-File -FilePath $PidFile -Encoding utf8

Write-Host ""
Write-Host "Services démarrés avec succès !" -ForegroundColor Green
Write-Host "  API Backend       : http://127.0.0.1:8000/health" -ForegroundColor Green
Write-Host "  Documentation API : http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "  Dashboard UI      : http://localhost:3000" -ForegroundColor Green
Write-Host ""
Write-Host "Pour arrêter tous les services, exécutez : .\stop.bat (ou .\stop.ps1)" -ForegroundColor Yellow

