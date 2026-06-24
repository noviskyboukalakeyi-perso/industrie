#!/usr/bin/env bash
# Lance API FastAPI, bridge MQTT et dashboard Next.js en arrière-plan.
# Usage : ./start.sh
# Arrêt : ./stop.sh  (ou Ctrl+C si lancé au premier plan)

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

RUN_DIR="$ROOT/.run"
LOG_DIR="$ROOT/logs"
PID_FILE="$RUN_DIR/pids"

mkdir -p "$RUN_DIR" "$LOG_DIR"

# --- Python (venv Windows ou Linux/Mac) ---
if [[ -x "$ROOT/.venv/Scripts/python.exe" ]]; then
  PYTHON="$ROOT/.venv/Scripts/python.exe"
  UVICORN="$ROOT/.venv/Scripts/uvicorn.exe"
elif [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
  UVICORN="$ROOT/.venv/bin/uvicorn"
else
  echo "[ERREUR] Environnement virtuel introuvable. Lance d'abord : python -m venv .venv"
  exit 1
fi

# --- npm ---
if command -v npm.cmd >/dev/null 2>&1; then
  NPM="npm.cmd"
elif command -v npm >/dev/null 2>&1; then
  NPM="npm"
else
  echo "[ERREUR] npm introuvable. Installe Node.js."
  exit 1
fi

# --- Vérifications ---
if command -v docker >/dev/null 2>&1; then
  if docker ps -a --format '{{.Names}}' | grep -q "^smart-warehouse-mongo$"; then
    if ! docker ps --format '{{.Names}}' | grep -q "^smart-warehouse-mongo$"; then
      echo "[INFO] Démarrage du conteneur MongoDB existant..."
      docker start smart-warehouse-mongo >/dev/null
    fi
  else
    echo "[INFO] Lancement du conteneur MongoDB..."
    docker run -d --name smart-warehouse-mongo -p 27017:27017 mongo:latest >/dev/null
  fi
else
  echo "[AVERTISSEMENT] Docker non détecté. Assurez-vous que MongoDB tourne sur le port 27017."
fi

if ! "$PYTHON" -c "import uvicorn, fastapi, pymongo, pandas" 2>/dev/null; then
  echo "[INFO] Installation des dépendances Python..."
  "$PYTHON" -m pip install pandas requests fastapi uvicorn pymongo
fi

echo "[INFO] Migration des données vers MongoDB..."
"$PYTHON" scripts/mongo_migration.py

if [[ ! -d "$ROOT/smart-warehouse-dashboard/node_modules" ]]; then
  echo "[INFO] node_modules absent, npm install en cours..."
  (cd "$ROOT/smart-warehouse-dashboard" && "$NPM" install)
fi

if [[ -f "$PID_FILE" ]]; then
  echo "[AVERTISSEMENT] Des services semblent déjà lancés ($PID_FILE)."
  echo "              Exécute ./stop.sh avant de relancer."
  exit 1
fi

echo "========================================"
echo "  Démarrage Smart Warehouse"
echo "  Racine : $ROOT"
echo "========================================"

# --- API FastAPI ---
echo "[1/2] API FastAPI → http://127.0.0.1:8000"
"$UVICORN" scripts.warehouse_api:app --host 127.0.0.1 --port 8000 \
  >> "$LOG_DIR/api.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 2

# --- Front-end Next.js ---
echo "[2/2] Dashboard → http://localhost:3000"
(
  cd "$ROOT/smart-warehouse-dashboard"
  "$NPM" run dev
) >> "$LOG_DIR/frontend.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 3

echo ""
echo "Services démarrés. Logs dans : $LOG_DIR/"
echo "  - api.log"
echo "  - frontend.log"
echo ""
echo "URLs :"
echo "  API       : http://127.0.0.1:8000/health"
echo "  Dashboard : http://localhost:3000"
echo ""
echo "Arrêter tout : ./stop.sh"
echo "Suivre les logs : tail -f logs/api.log logs/frontend.log"
