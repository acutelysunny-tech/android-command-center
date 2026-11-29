import sqlite3
import subprocess

from flask import Flask, redirect, render_template, url_for

from init_db import DB_NAME, init_db

app = Flask(__name__)

init_db()


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    with get_db_connection() as conn:
        sms_logs = conn.execute(
            "SELECT * FROM sms_logs ORDER BY id DESC LIMIT 5"
        ).fetchall()
        location_logs = conn.execute(
            "SELECT * FROM location_logs ORDER BY id DESC LIMIT 5"
        ).fetchall()
        camera_logs = conn.execute(
            "SELECT * FROM camera_logs ORDER BY id DESC LIMIT 5"
        ).fetchall()
        sensor_logs = conn.execute(
            "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 5"
        ).fetchall()

    return render_template(
        "index.html",
        sms_logs=sms_logs,
        location_logs=location_logs,
        camera_logs=camera_logs,
        sensor_logs=sensor_logs,
    )


@app.route("/trigger/location", methods=["POST"])
def trigger_location():
    subprocess.run(["python3", "location_tracker.py"], check=False)
    return redirect(url_for("index"))


@app.route("/trigger/photo", methods=["POST"])
def trigger_photo():
    subprocess.run(["python3", "security_trap.py"], check=False)
    return redirect(url_for("index"))


@app.route("/trigger/sensor", methods=["POST"])
def trigger_sensor():
    subprocess.run(["python3", "sensor_telemetry.py"], check=False)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
