"""SQLite storage for detection history and settings."""
import json
import os
import sqlite3
from datetime import datetime
import config


def _conn(path=None):
    path = path or config.DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    return c


def init_db(path=None):
    c = _conn(path)
    with c:
        c.execute("""CREATE TABLE IF NOT EXISTS detection_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            left_hand_count INTEGER NOT NULL,
            right_hand_count INTEGER NOT NULL,
            total_fingers INTEGER NOT NULL,
            detected_hands INTEGER NOT NULL,
            gesture_name TEXT NOT NULL)""")
        c.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    c.close()


def add_detection(left, right, total, hands, gesture, path=None):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c = _conn(path)
    with c:
        cur = c.execute(
            "INSERT INTO detection_history (timestamp,left_hand_count,right_hand_count,"
            "total_fingers,detected_hands,gesture_name) VALUES (?,?,?,?,?,?)",
            (ts, left, right, total, hands, gesture))
        rid = cur.lastrowid
    c.close()
    return rid


def get_history(limit=None, path=None):
    c = _conn(path)
    rows = c.execute("SELECT * FROM detection_history ORDER BY id DESC LIMIT ?",
                     (limit or config.HISTORY_LIMIT,)).fetchall()
    c.close()
    out = []
    for r in rows:
        date, time_ = r["timestamp"].split(" ")
        out.append({"id": r["id"], "date": date, "time": time_,
                    "left": r["left_hand_count"], "right": r["right_hand_count"],
                    "total": r["total_fingers"], "hands": r["detected_hands"],
                    "gesture": r["gesture_name"]})
    return out


def clear_history(path=None):
    c = _conn(path)
    with c:
        c.execute("DELETE FROM detection_history")
    c.close()


def get_setting(key, default=None, path=None):
    c = _conn(path)
    row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    c.close()
    return json.loads(row["value"]) if row else default


def set_setting(key, value, path=None):
    c = _conn(path)
    with c:
        c.execute("INSERT INTO settings(key,value) VALUES(?,?) "
                  "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(value)))
    c.close()
