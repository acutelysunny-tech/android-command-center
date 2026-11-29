import sqlite3

DB_NAME = "device_logs.db"


def ensure_column(conn, table, column, definition):
    columns = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS sms_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                sender TEXT,
                body TEXT,
                is_priority INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS location_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                latitude REAL,
                longitude REAL,
                altitude REAL,
                accuracy REAL,
                provider TEXT
            );

            CREATE TABLE IF NOT EXISTS camera_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                photo_path TEXT,
                status TEXT
            );

            CREATE TABLE IF NOT EXISTS sensor_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                sensor_name TEXT,
                reading_data TEXT
            );

            CREATE TABLE IF NOT EXISTS telemetry_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                battery_level INTEGER,
                status TEXT
            );
        """)

        ensure_column(conn, "sms_logs", "timestamp", "DATETIME")
        ensure_column(conn, "sms_logs", "sender", "TEXT")
        ensure_column(conn, "sms_logs", "body", "TEXT")
        ensure_column(conn, "sms_logs", "is_priority", "INTEGER DEFAULT 0")

        ensure_column(conn, "location_logs", "timestamp", "DATETIME")
        ensure_column(conn, "location_logs", "latitude", "REAL")
        ensure_column(conn, "location_logs", "longitude", "REAL")
        ensure_column(conn, "location_logs", "altitude", "REAL")
        ensure_column(conn, "location_logs", "accuracy", "REAL")
        ensure_column(conn, "location_logs", "provider", "TEXT")

        ensure_column(conn, "camera_logs", "timestamp", "DATETIME")
        ensure_column(conn, "camera_logs", "photo_path", "TEXT")
        ensure_column(conn, "camera_logs", "status", "TEXT")

        ensure_column(conn, "sensor_logs", "timestamp", "DATETIME")
        ensure_column(conn, "sensor_logs", "sensor_name", "TEXT")
        ensure_column(conn, "sensor_logs", "reading_data", "TEXT")

        ensure_column(conn, "telemetry_logs", "timestamp", "DATETIME")
        ensure_column(conn, "telemetry_logs", "battery_level", "INTEGER")
        ensure_column(conn, "telemetry_logs", "status", "TEXT")


if __name__ == "__main__":
    init_db()
