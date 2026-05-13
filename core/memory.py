import sqlite3
import os

class Memory:
    def __init__(self, db_path: str = "data/agent_memory.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else '.', exist_ok=True)
        # 允许多线程访问（check_same_thread=False）
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        self.conn.commit()

    def add_message(self, role: str, content: str):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO conversations (role, content) VALUES (?, ?)", (role, content))
        self.conn.commit()

    def get_history(self, limit: int = 10) -> list:
        cursor = self.conn.cursor()
        cursor.execute("SELECT role, content FROM conversations ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        return [{"role": row[0], "content": row[1]} for row in reversed(rows)]

    def set_preference(self, key: str, value: str):
        cursor = self.conn.cursor()
        cursor.execute("REPLACE INTO preferences (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()

    def get_preference(self, key: str) -> str:
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else None

    def close(self):
        self.conn.close()