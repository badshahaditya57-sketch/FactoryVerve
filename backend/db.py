"""Small SQLite work-order store for the prototype. Render ephemeral FS is not persistent."""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

DB_PATH = os.getenv("FACTORYVERVE_DB_PATH", os.getenv("FACTORYGUARD_DB_PATH", str(Path(__file__).resolve().parent / "factoryverve.sqlite3")))

def connect():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS work_orders (
            id TEXT PRIMARY KEY, asset_id TEXT NOT NULL, title TEXT NOT NULL,
            priority TEXT NOT NULL, status TEXT NOT NULL,
            created_at TEXT NOT NULL, notes TEXT NOT NULL DEFAULT ''
        )""")
        conn.commit()

def list_orders():
    init_db()
    with connect() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM work_orders ORDER BY created_at DESC")]

def add_order(asset_id, title, priority, notes=""):
    init_db()
    obj = {"id": "WO-" + uuid4().hex[:8].upper(), "asset_id": asset_id, "title": title,
           "priority": priority, "status": "open", "created_at": datetime.now(timezone.utc).isoformat(), "notes": notes}
    with connect() as conn:
        conn.execute("INSERT INTO work_orders VALUES (:id, :asset_id, :title, :priority, :status, :created_at, :notes)", obj)
        conn.commit()
    return obj

def update_order(order_id, status):
    init_db()
    with connect() as conn:
        cursor = conn.execute("UPDATE work_orders SET status = ? WHERE id = ?", (status, order_id))
        conn.commit()
        if not cursor.rowcount:
            return None
        row = conn.execute("SELECT * FROM work_orders WHERE id = ?", (order_id,)).fetchone()
        return dict(row)
