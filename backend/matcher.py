import re
import sqlite3
from typing import Any

STOPWORDS = {
    "the", "is", "are", "a", "an", "of", "to", "for", "in", "on", "ki", "ka",
    "ke", "hai", "hain", "mein", "aur", "ya", "kya", "please", "btao"
}


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> set[str]:
    norm = normalize_text(text)
    return {t for t in norm.split() if len(t) > 1 and t not in STOPWORDS}


def build_fts_query(user_message: str) -> str:
    tokens = [t for t in normalize_text(user_message).split() if len(t) > 1]
    if not tokens:
        return ""
    safe_tokens = [f'"{t}"' for t in tokens[:10]]
    return " OR ".join(safe_tokens)


def find_best_answer(
    conn: sqlite3.Connection,
    user_message: str,
    threshold: float = 0.22,
) -> dict[str, Any]:
    norm_query = normalize_text(user_message)
    query_tokens = tokenize(user_message)
    cur = conn.cursor()

    exact = cur.execute(
        """
        SELECT id, category, question, answer
        FROM kb_entries
        WHERE is_active = 1 AND LOWER(TRIM(question)) = ?
        LIMIT 1
        """,
        (norm_query,),
    ).fetchone()
    if exact:
        return {
            "reply": exact["answer"],
            "matched_question": exact["question"],
            "category": exact["category"],
            "confidence": 1.0,
            "source": "exact",
        }

    candidates = []
    fts_query = build_fts_query(user_message)
    if fts_query:
        try:
            candidates = cur.execute(
                """
                SELECT e.id, e.category, e.question, e.keywords, e.answer, bm25(kb_fts) AS rank
                FROM kb_fts
                JOIN kb_entries e ON e.id = kb_fts.rowid
                WHERE kb_fts MATCH ? AND e.is_active = 1
                ORDER BY rank
                LIMIT 25
                """,
                (fts_query,),
            ).fetchall()
        except sqlite3.OperationalError:
            candidates = []

    if not candidates:
        candidates = cur.execute(
            """
            SELECT id, category, question, keywords, answer, 0.0 AS rank
            FROM kb_entries
            WHERE is_active = 1
            LIMIT 200
            """
        ).fetchall()

    best_row = None
    best_score = 0.0

    for row in candidates:
        doc_tokens = tokenize(f"{row['question']} {row['keywords']}")
        if not query_tokens or not doc_tokens:
            overlap = 0.0
        else:
            inter = len(query_tokens & doc_tokens)
            overlap = inter / max(len(query_tokens), 1)

        substring_bonus = 0.25 if (norm_query and norm_query in normalize_text(row["question"])) else 0.0
        score = min(1.0, overlap + substring_bonus)

        if score > best_score:
            best_score = score
            best_row = row

    if best_row and best_score >= threshold:
        return {
            "reply": best_row["answer"],
            "matched_question": best_row["question"],
            "category": best_row["category"],
            "confidence": round(best_score, 3),
            "source": "kb_match",
        }

    return {
        "reply": (
            "Maaf kijiye, mujhe is sawal ka exact jawab hamare database mein nahi mila. "
            "Meherbani kar ke medicine ka naam ya sawal thora wazeh likhein, ya hamare pharmacist se rabta karein."
        ),
        "matched_question": None,
        "category": "fallback",
        "confidence": round(best_score, 3),
        "source": "fallback",
    }
