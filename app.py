import sqlite3
import subprocess
from flask import Flask, redirect, render_template, url_for

app = Flask(__name__)
DB_NAME = "device_logs.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sms_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS location_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS camera_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sensor_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db_connection()
    sms_logs = conn.execute("SELECT * FROM sms_logs ORDER BY id DESC LIMIT 5").fetchall()
    location_logs = conn.execute("SELECT * FROM location_logs ORDER BY id DESC LIMIT 5").fetchall()
    camera_logs = conn.execute("SELECT * FROM camera_logs ORDER BY id DESC LIMIT 5").fetchall()
    sensor_logs = conn.execute("SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 5").fetchall()
    conn.close()
    return render_template(
        "index.html",
        sms_logs=sms_logs,
        location_logs=location_logs,
        camera_logs=camera_logs,
        sensor_logs=sensor_logs
    )

@app.route("/trigger/location", methods=["POST"])
def trigger_location():
    subprocess.run(["python", "location_tracker.py"])
    return redirect(url_for("index"))

@app.route("/trigger/photo", methods=["POST"])
def trigger_photo():
    subprocess.run(["python", "security_trap.py"])
    return redirect(url_for("index"))

@app.route("/trigger/sensor", methods=["POST"])
def trigger_sensor():
    subprocess.run(["python", "sensor_telemetry.py"])
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
