import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "medical_chatbot.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS kb_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL DEFAULT 'general',
                question TEXT NOT NULL,
                keywords TEXT NOT NULL DEFAULT '',
                answer TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            )
            """
        )

        cur.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS kb_fts USING fts5(
                question,
                keywords,
                answer,
                content='kb_entries',
                content_rowid='id'
            )
            """
        )

        cur.execute(
            """
            CREATE TRIGGER IF NOT EXISTS kb_ai AFTER INSERT ON kb_entries BEGIN
                INSERT INTO kb_fts(rowid, question, keywords, answer)
                VALUES (new.id, new.question, new.keywords, new.answer);
            END;
            """
        )
        cur.execute(
            """
            CREATE TRIGGER IF NOT EXISTS kb_ad AFTER DELETE ON kb_entries BEGIN
                INSERT INTO kb_fts(kb_fts, rowid, question, keywords, answer)
                VALUES ('delete', old.id, old.question, old.keywords, old.answer);
            END;
            """
        )
        cur.execute(
            """
            CREATE TRIGGER IF NOT EXISTS kb_au AFTER UPDATE ON kb_entries BEGIN
                INSERT INTO kb_fts(kb_fts, rowid, question, keywords, answer)
                VALUES ('delete', old.id, old.question, old.keywords, old.answer);
                INSERT INTO kb_fts(rowid, question, keywords, answer)
                VALUES (new.id, new.question, new.keywords, new.answer);
            END;
            """
        )

        cur.execute(
            "CREATE INDEX IF NOT EXISTS idx_kb_category ON kb_entries(category)"
        )
        conn.commit()
    finally:
        conn.close()
