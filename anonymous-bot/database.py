"""Async SQLite database helper using aiosqlite."""
import aiosqlite
import logging

CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    telegram_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_MESSAGES = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    message_type TEXT NOT NULL,
    telegram_message_id INTEGER,
    reply_to INTEGER,
    content TEXT,
    file_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


class Database:
    def __init__(self, path: str):
        self.path = path
        self._conn = None

    async def setup(self):
        """Create tables if they don't exist."""
        logging.info("Setting up database: %s", self.path)
        self._conn = await aiosqlite.connect(self.path)
        await self._conn.execute("PRAGMA foreign_keys = ON;")
        await self._conn.execute(CREATE_USERS)
        await self._conn.execute(CREATE_MESSAGES)
        await self._conn.commit()

    async def close(self):
        if self._conn:
            await self._conn.close()

    async def add_user(self, telegram_id: int, username: str | None, first_name: str | None):
        """Insert or ignore user."""
        await self._conn.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username, first_name) VALUES (?, ?, ?)",
            (telegram_id, username, first_name),
        )
        await self._conn.commit()

    async def save_message(self, sender_id: int, receiver_id: int, message_type: str, content: str | None = None, file_id: str | None = None, telegram_message_id: int | None = None, reply_to: int | None = None) -> int:
        """Save a message and return its DB id."""
        cursor = await self._conn.execute(
            "INSERT INTO messages (sender_id, receiver_id, message_type, content, file_id, telegram_message_id, reply_to) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (sender_id, receiver_id, message_type, content, file_id, telegram_message_id, reply_to),
        )
        await self._conn.commit()
        return cursor.lastrowid

    async def get_message(self, message_id: int):
        cursor = await self._conn.execute("SELECT * FROM messages WHERE id = ?", (message_id,))
        row = await cursor.fetchone()
        return row

    async def update_telegram_message_id(self, message_id: int, telegram_message_id: int):
        await self._conn.execute("UPDATE messages SET telegram_message_id = ? WHERE id = ?", (telegram_message_id, message_id))
        await self._conn.commit()

