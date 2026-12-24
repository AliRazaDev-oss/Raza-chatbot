import json
from pathlib import Path
from database import init_db, get_connection

SAMPLE_FILE = Path(__file__).resolve().parent / "sample_kb.json"


def seed_from_json(json_path: Path = SAMPLE_FILE) -> int:
    init_db()
    data = json.loads(json_path.read_text(encoding="utf-8-sig"))

    conn = get_connection()
    try:
        cur = conn.cursor()
        existing = cur.execute("SELECT COUNT(*) FROM kb_entries").fetchone()[0]
        if existing > 0:
            return existing

        rows = [
            (
                item.get("category", "general"),
                item["question"].strip(),
                item.get("keywords", "").strip(),
                item["answer"].strip(),
                1,
            )
            for item in data
        ]

        cur.executemany(
            """
            INSERT INTO kb_entries (category, question, keywords, answer, is_active)
            VALUES (?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
        return len(rows)
    finally:
        conn.close()


if __name__ == "__main__":
    count = seed_from_json()
    print(f"Knowledge base ready. Total entries: {count}")
