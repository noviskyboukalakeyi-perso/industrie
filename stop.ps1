# Arrête les services lancés par start.ps1

$Root = $PSScriptRoot
$PidFile = Join-Path $Root ".run\pids"

if (-not (Test-Path $PidFile)) {
    Write-Host "[INFO] Aucun service enregistré."
    exit 0
}

Write-Host "Arrêt des services..."
Get-Content $PidFile | ForEach-Object {
    $pidNum = [int]$_.Trim()
    if ($pidNum -gt 0) {
        $proc = Get-Process -Id $pidNum -ErrorAction SilentlyContinue
        if ($proc) {
            Stop-Process -Id $pidNum -Force -ErrorAction SilentlyContinue
            Write-Host "  PID $pidNum arrêté"
        }
    }
}

Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
Write-Host "Terminé."
