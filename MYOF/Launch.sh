#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY_CMD="$(command -v python3 || command -v python || true)"
if [ -z "$PY_CMD" ]; then
  echo "[MYOF ERROR] Python 3.10+ not found."
  exit 1
fi
exec "$PY_CMD" myof_manager.py "$@"
