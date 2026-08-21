import datetime
import json
import sqlite3
import subprocess

DB_NAME = "device_logs.db"


def init_db():
  """Initializes the sensor logs table in SQLite."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            sensor_name TEXT,
            reading_data TEXT
        )
    """)
  conn.commit()
  conn.close()


def fetch_sensor_data():
  """Fetches live telemetry from available device sensors."""
  print("-> Polling device hardware sensors (light/accelerometer)...")
  try:
    # -s light polls the ambient light sensor (-s accelerometer is also an option)
    result = subprocess.run(
        ["termux-sensor", "-s", "light", "-n", "1"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
        timeout=10,
    )
    return json.loads(result.stdout)
  except subprocess.TimeoutExpired:
    print("-> Sensor polling timed out.")
    return {}
  except Exception as e:
    print(f"-> Error reading sensors: {e}")
    return {}


def log_telemetry():
  init_db()
  sensor_data = fetch_sensor_data()

  if not sensor_data:
    print("-> No sensor telemetry captured.")
    return

  timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()

  logged_count = 0
  for sensor_name, values in sensor_data.items():
    reading_str = json.dumps(values)
    cursor.execute(
        """
            INSERT INTO sensor_logs (timestamp, sensor_name, reading_data)
            VALUES (?, ?, ?)
        """,
        (timestamp, sensor_name, reading_str),
    )
    logged_count += 1
    print(f"\n[TELEMETRY LOGGED]")
    print(f"   Sensor: {sensor_name}")
    print(f"   Values: {reading_str}")

  conn.commit()
  conn.close()
  print(f"\nSuccessfully saved {logged_count} sensor metric(s) to {DB_NAME}!")


if __name__ == "__main__":
  log_telemetry()
