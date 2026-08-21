import datetime
import os
import sqlite3
import subprocess

DB_NAME = "device_logs.db"
PHOTO_DIR = "captured_photos"


def init_db():
  """Initializes the camera logs table in SQLite."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS camera_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            photo_path TEXT,
            status TEXT
        )
    """)
  conn.commit()
  conn.close()


def capture_security_photo():
  init_db()
  
  # Ensure photo storage directory exists
  if not os.path.exists(PHOTO_DIR):
    os.makedirs(PHOTO_DIR)

  timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
  photo_path = f"{PHOTO_DIR}/intruder_{timestamp_str}.jpg"

  print("-> Activating camera trap...")
  try:
    # -c 0 uses the back camera (use -c 1 for front camera)
    result = subprocess.run(
        ["termux-camera-photo", "-c", "1", photo_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
        timeout=10,
    )
    
    # Log the successful capture in SQLite
    db_timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
            INSERT INTO camera_logs (timestamp, photo_path, status)
            VALUES (?, ?, ?)
        """,
        (db_timestamp, photo_path, "SUCCESS"),
    )
    conn.commit()
    conn.close()

    print(f"\n[SECURITY TRAP TRIGGERED]")
    print(f"   Photo successfully saved to: {photo_path}")
    print(f"   Logged event to {DB_NAME}!")

  except subprocess.TimeoutExpired:
    print("-> Camera capture timed out.")
  except Exception as e:
    print(f"-> Error capturing photo: {e}")


if __name__ == "__main__":
  capture_security_photo()
