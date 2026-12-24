from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Literal
from llm_engine import generate_reply

app = FastAPI()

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

GREETINGS = ("hi", "hello", "hey", "salam", "assalam", "aoa")

@app.get("/")
def root():
    return {"status": "ok", "service": "Razaweb AI Chatbot"}

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    text = req.message.strip().lower()
    if text in GREETINGS:
        return {"reply": "Walaikum Assalam! Main Razaweb AI Chatbot hoon. Aap kya poochhna chahte hain?"}

    history_dicts = [m.model_dump() for m in req.history]
    reply = generate_reply(req.message, history_dicts)
    return {"reply": reply}
