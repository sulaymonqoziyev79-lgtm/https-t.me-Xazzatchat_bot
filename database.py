import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class Database:
    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        con = sqlite3.connect(self.path, timeout=30)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA foreign_keys=ON")
        return con

    def initialize(self):
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    display_name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            con.execute("CREATE INDEX IF NOT EXISTS idx_messages_chat_id ON messages(chat_id, id)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_messages_user_id ON messages(chat_id, user_id)")

    def save_message(self, chat_id, user_id, display_name, role, content):
        now = datetime.now(timezone.utc).isoformat()
        with self.connect() as con:
            con.execute(
                """INSERT INTO messages
                (chat_id,user_id,display_name,role,content,created_at)
                VALUES (?,?,?,?,?,?)""",
                (chat_id, user_id, display_name[:120], role, content[:6000], now)
            )

    def get_context(self, chat_id, limit=12):
        with self.connect() as con:
            rows = con.execute(
                """SELECT role, display_name, content FROM messages
                   WHERE chat_id=? ORDER BY id DESC LIMIT ?""",
                (chat_id, limit)
            ).fetchall()
        rows.reverse()
        return [
            {"role": role, "content": (f"{name}: " if role == "user" else "") + content}
            for role, name, content in rows
        ]

    def forget_user(self, chat_id, user_id):
        with self.connect() as con:
            con.execute(
                "DELETE FROM messages WHERE chat_id=? AND user_id=?",
                (chat_id, user_id)
            )
