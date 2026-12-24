import json
from pathlib import Path

RULES_PATH = Path(__file__).resolve().parent.parent / "data" / "rules.json"


def load_rules() -> list[dict]:
    if not RULES_PATH.exists():
        return []
    with RULES_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)
    return data if isinstance(data, list) else []


def find_local_reply(message: str, rules: list[dict]) -> str | None:
    normalized = message.strip().lower()
    if not normalized:
        return None

    for rule in rules:
        keywords = rule.get("keywords") or []
        if not keywords and rule.get("keyword"):
            keywords = [rule["keyword"]]

        for kw in keywords:
            token = str(kw).strip().lower()
            if token and token in normalized:
                return str(rule.get("reply", ""))
    return None