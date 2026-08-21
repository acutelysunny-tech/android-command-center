import sqlite3
import subprocess
import json
import time
from datetime import datetime

def run_termux_command(cmd, timeout=3):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        print(f"[{datetime.now()}] Warning: {cmd[0]} timed out. Ensure location/battery permissions are granted.")
    except Exception as e:
        print(f"[{datetime.now()}] Error executing {cmd}: {e}")
    return None

def log_location():
    data = run_termux_command(["termux-location", "-p", "gps"], timeout=6)
    if data:
        lat = str(data.get("latitude", "0.0"))
        lon = str(data.get("longitude", "0.0"))
        conn = sqlite3.connect("device_logs.db")
        conn.execute("INSERT INTO location_logs (latitude, longitude) VALUES (?, ?)", (lat, lon))
        conn.commit()
        conn.close()
        print(f"[{datetime.now()}] Location logged: Lat {lat}, Lon {lon}")

def log_telemetry():
    data = run_termux_command(["termux-battery-status"])
    if data:
        percentage = data.get("percentage", 0)
        status = data.get("status", "UNKNOWN")
        conn = sqlite3.connect("device_logs.db")
        conn.execute("INSERT INTO telemetry_logs (battery_level, status) VALUES (?, ?)", (percentage, status))
        conn.commit()
        conn.close()
        print(f"[{datetime.now()}] Telemetry logged: Battery {percentage}% ({status})")

def main():
    print("Starting Android Command Center Automation Daemon...")
    while True:
        log_location()
        log_telemetry()
        # Wait for 5 minutes before the next poll
        time.sleep(300)

if __name__ == "__main__":
    main()
