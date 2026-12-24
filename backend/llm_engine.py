import json
import os
import urllib.request
from pathlib import Path
from typing import List, Dict

KB_PATH = Path(__file__).with_name("medical_kb.json")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

def load_kb() -> List[Dict]:
    if not KB_PATH.exists():
        return []
    try:
        return json.loads(KB_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []

def retrieve_context(query: str, kb: List[Dict], limit: int = 3) -> List[str]:
    q_words = {w for w in query.lower().replace("?", "").split() if len(w) > 2}
    scored = []
    for item in kb:
        hay = f"{item.get('question','')} {' '.join(item.get('keywords',[]))} {item.get('answer','')}".lower()
        score = sum(1 for w in q_words if w in hay)
        if score > 0:
            scored.append((score, item.get("answer", "")))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [ans for _, ans in scored[:limit] if ans]

def generate_reply(message: str, history: List[Dict]) -> str:
    kb = load_kb()
    contexts = retrieve_context(message, kb)

    system_prompt = (
        "Tum Razaweb Medical Store ke intelligent assistant ho. "
        "Roman Urdu mein clear, helpful aur short jawab do. "
        "Agar medical dosing ya serious symptoms hon to doctor/pharmacist se mashwara ka zaroor kaho."
    )
    if contexts:
        system_prompt += "\nRelevant KB Context:\n- " + "\n- ".join(contexts)

    messages = [{"role": "system", "content": system_prompt}]
    for h in history[-8:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": message})

    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            OLLAMA_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data.get("message", {}).get("content", "").strip()
            if content:
                return content
    except Exception:
        pass

    if contexts:
        return contexts[0]
    return f"Aap ne poochha: '{message}'. Behtar jawab ke liye local Ollama model run karein ya mazeed details dein."
