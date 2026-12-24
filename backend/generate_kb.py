import json
from pathlib import Path

BASE_QA = [
    ("store_hours", "medical store kab khulta hai?", ["hours", "timing", "open", "close"], "Hamara medical store rozana subah 9:00 AM se raat 11:30 PM tak khula rehta hai."),
    ("delivery", "home delivery charges kya hain?", ["delivery", "shipping", "charges"], "Ji haan, home delivery available hai. Standard charges area ke mutabiq hotay hain."),
    ("general_ai", "aap kya kar sakte hain?", ["capabilities", "help", "ai"], "Main medical store ki maloomat ke sath aam sawalat, study concepts aur basic coding mein madad kar sakta hoon."),
    ("study_tips", "exam ki tayari kaise karein?", ["study", "exam", "revision"], "Active recall, short notes aur past questions se practice karein; har 45-50 minute baad 10 minute break lein."),
    ("coding_fastapi", "fastapi kya hai?", ["fastapi", "python", "api"], "FastAPI Python ka tez modern web framework hai jo type hints aur automatic OpenAPI docs ke sath REST APIs banata hai."),
    ("nursing_basics", "infection control kyun zaroori hai?", ["infection", "hygiene", "handwashing"], "Hand hygiene aur sterile technique cross-contamination aur hospital-acquired infections ko roktay hain."),
]

PREFIXES = ["", "please ", "bataiye ", "kya ", "mujhe batao "]

def main():
    entries = []
    for cat, q, kw, ans in BASE_QA:
        for p in PREFIXES:
            entries.append({
                "category": cat,
                "question": f"{p}{q}".strip(),
                "keywords": kw,
                "answer": ans,
            })
    Path("medical_kb.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated medical_kb.json with {len(entries)} entries.")

if __name__ == "__main__":
    main()
