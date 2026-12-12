import sqlite3
from datetime import datetime
import psutil

DB_NAME = "drive_health.db"

def connect():
    return sqlite3.connect(DB_NAME)

def setup_database():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drive_health_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            device TEXT,
            mount_point TEXT,
            file_system TEXT,
            total_size_gb REAL,
            used_gb REAL,
            free_gb REAL,
            percent_used REAL,
            log_time TEXT
        )
    """)
    conn.commit()
    conn.close()

def log_drive_health():
    conn = connect()
    cursor = conn.cursor()
    log_time = datetime.now().isoformat()

    for partition in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            cursor.execute("""
                INSERT INTO drive_health_logs (
                    device, mount_point, file_system,
                    total_size_gb, used_gb, free_gb, percent_used, log_time
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                partition.device,
                partition.mountpoint,
                partition.fstype,
                round(usage.total / (1024 ** 3), 2),
                round(usage.used / (1024 ** 3), 2),
                round(usage.free / (1024 ** 3), 2),
                usage.percent,
                log_time
            ))
        except PermissionError:
            print(f"Permission denied for {partition.mountpoint}, skipping...")
            continue

    conn.commit()
    conn.close()
    print(f"✅ Drive health logged at {log_time}")

def get_recent_logs(limit=10):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT device, percent_used, log_time FROM drive_health_logs 
        ORDER BY log_time DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows