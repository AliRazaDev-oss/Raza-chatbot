import argparse
import csv
import json
from pathlib import Path
from database import init_db, get_connection


def load_rows(file_path: Path) -> list[tuple[str, str, str, str, int]]:
    suffix = file_path.suffix.lower()
    rows: list[tuple[str, str, str, str, int]] = []

    if suffix == ".json":
        data = json.loads(file_path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, list):
            raise ValueError("JSON root must be a list of Q&A objects.")
        for item in data:
            q = str(item.get("question", "")).strip()
            a = str(item.get("answer", "")).strip()
            if not q or not a:
                continue
            rows.append((
                str(item.get("category", "general")).strip() or "general",
                q,
                str(item.get("keywords", "")).strip(),
                a,
                1,
            ))
    elif suffix == ".csv":
        with file_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for item in reader:
                q = str(item.get("question", "")).strip()
                a = str(item.get("answer", "")).strip()
                if not q or not a:
                    continue
                rows.append((
                    str(item.get("category", "general")).strip() or "general",
                    q,
                    str(item.get("keywords", "")).strip(),
                    a,
                    1,
                ))
    else:
        raise ValueError("Unsupported file format. Use .json or .csv")

    return rows


def import_kb(file_path: Path, truncate: bool = False) -> int:
    init_db()
    rows = load_rows(file_path)
    if not rows:
        return 0

    conn = get_connection()
    try:
        cur = conn.cursor()
        if truncate:
            cur.execute("DELETE FROM kb_entries")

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
    parser = argparse.ArgumentParser(description="Bulk import Q&A into SQLite KB")
    parser.add_argument("file", help="Path to .json or .csv file")
    parser.add_argument("--replace", action="store_true", help="Clear existing entries before import")
    args = parser.parse_args()

    inserted = import_kb(Path(args.file), truncate=args.replace)
    print(f"Imported {inserted} entries successfully.")