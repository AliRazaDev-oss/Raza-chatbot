from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Literal

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[Message] = []

DELIVERY_KEYWORDS = ("delivery", "deliver", "shipping", "charges", "home delivery")
GREETINGS = ("hi", "hello", "hey", "salam", "assalam", "aoa")

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    text = req.message.strip().lower()

    if text in GREETINGS:
        return {
            "reply": "Walaikum Assalam! Main Razaweb AI Chatbot hoon. Aap kya poochhna chahte hain?"
        }

    if any(k in text for k in DELIVERY_KEYWORDS):
        return {
            "reply": "Ji haan, home delivery available hai. Standard charges aapke area ke mutabiq hotay hain."
        }

    # Yahan apna real LLM call lagayein (messages = system + req.history + current user message)
    return {
        "reply": f"Aap ne poochha: '{req.message}'. Real LLM ya RAG connect karte hi iska mukammal jawab aayega."
    }