import json
import sqlite3
import subprocess
import time
from datetime import datetime

DB_NAME = "device_logs.db"
POLL_INTERVAL_SECONDS = 300


def run_termux_command(cmd, timeout=3):
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        print(
            f"[{datetime.now()}] Warning: {cmd[0]} timed out. "
            "Ensure the required Termux permissions are granted."
        )
    except json.JSONDecodeError as error:
        print(f"[{datetime.now()}] Invalid JSON from {cmd[0]}: {error}")
    except OSError as error:
        print(f"[{datetime.now()}] Unable to execute {cmd[0]}: {error}")
    except Exception as error:
        print(f"[{datetime.now()}] Error executing {cmd}: {error}")
    return None


def log_location():
    data = run_termux_command(["termux-location", "-p", "gps"], timeout=6)
    if not data:
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    latitude = data.get("latitude", 0.0)
    longitude = data.get("longitude", 0.0)
    altitude = data.get("altitude", 0.0)
    accuracy = data.get("accuracy", 0.0)
    provider = data.get("provider", "unknown")

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute(
                """
                INSERT INTO location_logs
                    (timestamp, latitude, longitude, altitude, accuracy, provider)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (timestamp, latitude, longitude, altitude, accuracy, provider),
            )
        print(
            f"[{datetime.now()}] Location logged: "
            f"Lat {latitude}, Lon {longitude}, Accuracy {accuracy}m"
        )
    except sqlite3.Error as error:
        print(f"[{datetime.now()}] Database error logging location: {error}")


def log_telemetry():
    data = run_termux_command(["termux-battery-status"])
    if not data:
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    percentage = data.get("percentage", 0)
    status = data.get("status", "UNKNOWN")

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute(
                """
                INSERT INTO telemetry_logs (timestamp, battery_level, status)
                VALUES (?, ?, ?)
                """,
                (timestamp, percentage, status),
            )
        print(
            f"[{datetime.now()}] Telemetry logged: "
            f"Battery {percentage}% ({status})"
        )
    except sqlite3.Error as error:
        print(f"[{datetime.now()}] Database error logging telemetry: {error}")


def main():
    print("Starting Android Command Center Automation Daemon...")
    while True:
        log_location()
        log_telemetry()
        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
