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
if [[ ! -f "$ROOT/data/flipkart_inventory.sqlite" ]]; then
  echo "[INFO] Base SQLite absente, migration en cours..."
  "$PYTHON" scripts/sqlite_migration.py
fi

if [[ ! -d "$ROOT/smart-warehouse-dashboard/node_modules" ]]; then
  echo "[INFO] node_modules absent, npm install en cours..."
  (cd "$ROOT/smart-warehouse-dashboard" && "$NPM" install)
fi

if ! "$PYTHON" -c "import uvicorn, fastapi, paho.mqtt.client" 2>/dev/null; then
  echo "[INFO] Installation des dépendances Python..."
  "$PYTHON" -m pip install pandas requests fastapi uvicorn paho-mqtt
fi

# --- Mosquitto (optionnel : avertissement seulement) ---
if command -v nc >/dev/null 2>&1; then
  if ! nc -z 127.0.0.1 1883 2>/dev/null; then
    echo "[AVERTISSEMENT] Mosquitto ne répond pas sur 127.0.0.1:1883."
    echo "              Démarre le broker Mosquitto avant d'utiliser le bridge MQTT."
  fi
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
echo "[1/3] API FastAPI → http://127.0.0.1:8000"
"$UVICORN" scripts.warehouse_api:app --host 127.0.0.1 --port 8000 --reload \
  >> "$LOG_DIR/api.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 2

# --- Bridge MQTT ---
echo "[2/3] Bridge MQTT → Mosquitto 127.0.0.1:1883"
"$PYTHON" scripts/mqtt_bridge.py \
  >> "$LOG_DIR/bridge.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 1

# --- Front-end Next.js ---
echo "[3/3] Dashboard → http://localhost:3000"
(
  cd "$ROOT/smart-warehouse-dashboard"
  "$NPM" run dev
) >> "$LOG_DIR/frontend.log" 2>&1 &
echo $! >> "$PID_FILE"

sleep 3

echo ""
echo "Services démarrés. Logs dans : $LOG_DIR/"
echo "  - api.log"
echo "  - bridge.log"
echo "  - frontend.log"
echo ""
echo "URLs :"
echo "  API       : http://127.0.0.1:8000/health"
echo "  Dashboard : http://localhost:3000"
echo ""
echo "Arrêter tout : ./stop.sh"
echo "Suivre les logs : tail -f logs/api.log logs/bridge.log logs/frontend.log"
