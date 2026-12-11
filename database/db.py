import sqlite3
from datetime import datetime, timezone
from config.settings import DATABASE_PATH

def init_db():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS task_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type TEXT NOT NULL,
                task TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )

def save_task(task_type: str, task: str, result: str):
    init_db()
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            "INSERT INTO task_history(task_type, task, result, created_at) VALUES (?, ?, ?, ?)",
            (task_type, task, result, datetime.now(timezone.utc).isoformat())
        )

def get_history(limit: int = 50):
    init_db()
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM task_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
