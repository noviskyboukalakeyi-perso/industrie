#!/usr/bin/env bash
# Arrête les services lancés par start.sh

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$ROOT/.run/pids"

if [[ ! -f "$PID_FILE" ]]; then
  echo "[INFO] Aucun service enregistré ($PID_FILE)."
  exit 0
fi

echo "Arrêt des services..."

while read -r pid; do
  if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null || true
    echo "  PID $pid arrêté"
  fi
done < "$PID_FILE"

rm -f "$PID_FILE"
echo "Terminé."
