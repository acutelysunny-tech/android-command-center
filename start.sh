#!/bin/bash

echo "=========================================="
echo " Starting Android Command Center Suite"
echo "=========================================="

# 1. Ensure database tables exist
echo "[*] Checking SQLite database schema..."
python init_db.py

# 2. Start the background telemetry/location daemon
echo "[*] Launching hardware automation daemon..."
python daemon.py &
DAEMON_PID=$!

# 3. Start the Flask web dashboard
echo "[*] Launching Flask Web UI at http://127.0.0.1:5000..."
python app.py

# Clean up daemon if Flask is closed
kill $DAEMON_PID
