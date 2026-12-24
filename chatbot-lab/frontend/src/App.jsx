import React, { useState, useRef, useEffect } from "react";
import "./App.css";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const BOT_AVATAR_PRIMARY = "/bot.png";
const BOT_AVATAR_FALLBACK = "/bot-avatar.png";

const createId = () => {
  if (typeof crypto !== "undefined" && crypto.randomUUID) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
};

const formatTime = () =>
  new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

const INITIAL_MESSAGES = [
  {
    id: createId(),
    role: "assistant",
    content:
      "Assalam-o-Alaikum! Main Raza Web Medical Store Chatbot hoon. Aaj main aapki kya madad kar sakta hoon?",
    timestamp: formatTime(),
  },
];

const handleAvatarError = (e) => {
  const img = e.currentTarget;
  if (img.dataset.fallbackApplied) {
    img.style.display = "none";
    return;
  }
  img.dataset.fallbackApplied = "true";
  img.src = BOT_AVATAR_FALLBACK;
};

export default function App() {
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [copiedId, setCopiedId] = useState(null);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const adjustTextareaHeight = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
  };

  const handleInputChange = (e) => {
    setInput(e.target.value);
    if (error) setError("");
    adjustTextareaHeight();
  };

  const handleSend = async () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;

    const userMessage = {
      id: createId(),
      role: "user",
      content: trimmed,
      timestamp: formatTime(),
    };

    const nextMessages = [...messages, userMessage];
    const historyPayload = nextMessages
      .filter((m) => !m.isError)
      .map(({ role, content }) => ({ role, content }));

    setMessages(nextMessages);
    setInput("");
    setError("");
    setIsLoading(true);

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: trimmed,
          history: historyPayload,
        }),
      });

      if (!response.ok) {
        let errorDetail = `Server error (${response.status})`;
        try {
          const errData = await response.json();
          if (errData?.detail) errorDetail = errData.detail;
        } catch {
          // Response JSON na ho to default error message hi rakhein
        }
        throw new Error(errorDetail);
      }

      const data = await response.json();
      const botText =
        data?.reply ??
        data?.response ??
        data?.message ??
        data?.text ??
        "Backend se valid reply nahi mila.";

      const botMessage = {
        id: createId(),
        role: "assistant",
        content:
          typeof botText === "string"
            ? botText
            : JSON.stringify(botText, null, 2),
        timestamp: formatTime(),
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (err) {
      const msg =
        err.name === "TypeError"
          ? `Backend se connect nahi ho saka (${API_BASE_URL}). Check karein ke FastAPI server chal raha hai aur CORS enabled hai.`
          : err.message || "Kuch ghalat ho gaya. Dobara try karein.";

      setError(msg);
      setMessages((prev) => [
        ...prev,
        {
          id: createId(),
          role: "assistant",
          content: `Error: ${msg}`,
          isError: true,
          timestamp: formatTime(),
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearChat = () => {
    if (isLoading) return;
    setMessages(INITIAL_MESSAGES);
    setError("");
  };

  const handleCopy = async (id, text) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId(null), 1500);
    } catch {
      // Clipboard permission block hone par app crash na ho
    }
  };

  return (
    <div className="app-wrapper">
      <div className="chat-container">
        <header className="chat-header">
          <div className="header-left">
            <img
              src={BOT_AVATAR_PRIMARY}
              alt="Raza Web Medical Store Bot"
              className="bot-avatar"
              onError={handleAvatarError}
              style={{
                width: "40px",
                height: "40px",
                borderRadius: "50%",
                objectFit: "cover",
              }}
            />
            <div>
              <h1>Raza Web Medical Store</h1>
              <span className="status-text">
                <span className="status-dot" /> Online
              </span>
            </div>
          </div>
          <button
            type="button"
            className="clear-btn"
            onClick={handleClearChat}
            disabled={isLoading}
            title="Clear chat history"
          >
            Clear Chat
          </button>
        </header>

        <main className="chat-messages">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`message-row ${
                msg.role === "user" ? "user-row" : "bot-row"
              }`}
            >
              {msg.role !== "user" && (
                <img
                  src={BOT_AVATAR_PRIMARY}
                  alt="Raza Web Medical Store Bot"
                  onError={handleAvatarError}
                  style={{
                    width: "36px",
                    height: "36px",
                    borderRadius: "50%",
                    objectFit: "cover",
                    marginRight: "8px",
                    flexShrink: 0,
                  }}
                />
              )}

              <div
                className={`message-bubble ${
                  msg.role === "user"
                    ? "user-bubble"
                    : msg.isError
                    ? "error-bubble"
                    : "bot-bubble"
                }`}
              >
                <div className="message-content">{msg.content}</div>
                <div className="message-meta">
                  <span>{msg.timestamp}</span>
                  {!msg.isError && (
                    <button
                      type="button"
                      className="copy-btn"
                      onClick={() => handleCopy(msg.id, msg.content)}
                    >
                      {copiedId === msg.id ? "Copied" : "Copy"}
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="message-row bot-row">
              <img
                src={BOT_AVATAR_PRIMARY}
                alt="Raza Web Medical Store Bot"
                onError={handleAvatarError}
                style={{
                  width: "36px",
                  height: "36px",
                  borderRadius: "50%",
                  objectFit: "cover",
                  marginRight: "8px",
                  flexShrink: 0,
                }}
              />
              <div className="message-bubble bot-bubble typing-bubble">
                <span className="dot" />
                <span className="dot" />
                <span className="dot" />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </main>

        {error && (
          <div className="error-banner" role="alert">
            <span>{error}</span>
            <button
              type="button"
              onClick={() => setError("")}
              aria-label="Dismiss error"
            >
              ×
            </button>
          </div>
        )}

        <footer className="chat-input-area">
          <textarea
            ref={textareaRef}
            className="chat-input"
            placeholder="Apna message likhein... (Shift + Enter for new line)"
            value={input}
            onChange={handleInputChange}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={isLoading}
          />
          <button
            type="button"
            className="send-btn"
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
          >
            {isLoading ? "..." : "Send"}
          </button>
        </footer>
      </div>
    </div>
  );
}