import datetime
import json
import sqlite3
import subprocess

DB_NAME = "device_logs.db"


def init_db():
  """Initializes or updates the location logs table in SQLite."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS location_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            latitude REAL,
            longitude REAL,
            altitude REAL,
            accuracy REAL,
            provider TEXT
        )
    """)
  conn.commit()
  conn.close()


def fetch_location():
  """Fetches current device location via Termux-API with explicit logging."""
  print("-> Requesting GPS fix from Termux-API...")
  try:
    result = subprocess.run(
        ["termux-location", "-p", "gps"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )
    print("-> Raw GPS data received successfully.")
    return json.loads(result.stdout)
  except subprocess.TimeoutExpired:
    print("-> GPS timed out. Trying network provider fallback...")
    try:
      result = subprocess.run(
          ["termux-location", "-p", "network"],
          stdout=subprocess.PIPE,
          stderr=subprocess.PIPE,
          text=True,
          check=True,
          timeout=10,
      )
      print("-> Raw network location data received.")
      return json.loads(result.stdout)
    except Exception as e:
      print(f"-> Network fallback failed: {e}")
      return None
  except Exception as e:
    print(f"-> Error executing termux-location: {e}")
    return None


def log_location():
  print("Initializing database...")
  init_db()

  loc_data = fetch_location()

  if not loc_data:
    print("-> Error: Could not retrieve location data (loc_data is empty).")
    return

  timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  lat = loc_data.get("latitude", 0.0)
  lon = loc_data.get("longitude", 0.0)
  alt = loc_data.get("altitude", 0.0)
  acc = loc_data.get("accuracy", 0.0)
  provider = loc_data.get("provider", "unknown")

  print("Saving to SQLite database...")
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute(
      """
        INSERT INTO location_logs (timestamp, latitude, longitude, altitude, accuracy, provider)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
      (timestamp, lat, lon, alt, acc, provider),
  )
  conn.commit()
  conn.close()

  print("\n[SUCCESS: LOCATION CAPTURED & LOGGED]")
  print(f"   Latitude: {lat}")
  print(f"   Longitude: {lon}")
  print(f"   Accuracy: {acc} meters")
  print(f"   Provider: {provider}")


if __name__ == "__main__":
  log_location()

