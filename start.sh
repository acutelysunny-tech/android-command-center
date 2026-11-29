#!/bin/bash

set -e

PYTHON="${PYTHON:-python3}"
DAEMON_PID=""

cleanup() {
    if [ -n "$DAEMON_PID" ] && kill -0 "$DAEMON_PID" 2>/dev/null; then
        kill "$DAEMON_PID" 2>/dev/null || true
        wait "$DAEMON_PID" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM

cd "$(dirname "$0")"

echo "=========================================="
echo " Starting Android Command Center Suite"
echo "=========================================="

echo "[*] Checking SQLite database schema..."
"$PYTHON" init_db.py

echo "[*] Launching hardware automation daemon..."
"$PYTHON" daemon.py &
DAEMON_PID=$!

echo "[*] Launching Flask Web UI at http://127.0.0.1:5000..."
"$PYTHON" app.py
