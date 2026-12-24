from app.service import generate_reply


def test_local_rule_match():
    result = generate_reply("Assalam o Alaikum")
    assert result["source"] == "local"
    assert "Wa Alaikum Assalam" in result["reply"]


def test_fallback_when_no_match():
    result = generate_reply("quantum physics kya hai")
    assert result["source"] == "fallback"
    assert "saved jawab" in result["reply"]