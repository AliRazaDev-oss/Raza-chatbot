from app.rules import find_local_reply, load_rules

DEFAULT_REPLY = (
    "Jan is sawal ka saved jawab mere paas nahi hai. "
    "Aap 'hello', 'timings', ya 'price' likh kar try kar sakte hain."
)


def generate_reply(message: str) -> dict:
    clean_message = (message or "").strip()
    if not clean_message:
        return {
            "source": "fallback",
            "reply": "Please koi message likhein.",
        }

    rules = load_rules()
    local_reply = find_local_reply(clean_message, rules)
    if local_reply is not None:
        return {
            "source": "local",
            "reply": local_reply,
        }

    return {
        "source": "fallback",
        "reply": DEFAULT_REPLY,
    }