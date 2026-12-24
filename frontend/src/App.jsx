import { useEffect, useRef, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const INITIAL_MESSAGES = [
  {
    id: "welcome",
    role: "assistant",
    content: "Assalam-o-Alaikum! Main Razaweb AI Chatbot hoon. Aaj main aapki kya madad kar sakta hoon?",
  },
];

export default function App() {
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function sendMessage(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;

    const nextMessages = [...messages, { id: crypto.randomUUID(), role: "user", content: text }];
    setMessages(nextMessages);
    setInput("");
    setError("");
    setLoading(true);

    try {
      const history = nextMessages
        .filter((m) => m.id !== "welcome")
        .slice(-10)
        .map(({ role, content }) => ({ role, content }));

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history }),
      });

      if (!response.ok) {
        let errorDetail = `Server error (${response.status})`;
        try {
          const errData = await response.json();
          if (errData?.detail) errorDetail = errData.detail;
        } catch {
          // ignore non-JSON error body
        }
        throw new Error(errorDetail);
      }

      const data = await response.json();
      setMessages((prev) => [
        ...prev,
        { id: crypto.randomUUID(), role: "assistant", content: data.reply || "Koi jawab nahi mila." },
      ]);
    } catch (err) {
      const msg =
        err instanceof TypeError
          ? `Backend se connect nahi ho saka (${API_BASE_URL}). Check karein ke FastAPI server chal raha hai aur CORS enabled hai.`
          : err.message || "Unexpected error";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // ignore clipboard errors
    }
  }

  return (
    <div className="app-shell">
      <div className="chat-container">
        <header className="chat-header">
          <div className="header-left">
            <img src="/bot-avatar.svg" alt="Razaweb AI Chatbot" className="bot-avatar" />
            <div>
              <h1>Razaweb AI Chatbot</h1>
              <p className="status-text">{loading ? "Soch raha hai..." : "Online"}</p>
            </div>
          </div>
          <button
            type="button"
            className="clear-btn"
            onClick={() => {
              setMessages(INITIAL_MESSAGES);
              setError("");
            }}
          >
            Clear
          </button>
        </header>

        <main className="chat-messages">
          {messages.map((m) => (
            <div key={m.id} className={`message-row ${m.role}`}>
              <div className="message-bubble">
                <div className="message-content">{m.content}</div>
                {m.role === "assistant" && (
                  <button type="button" className="copy-btn" onClick={() => copyText(m.content)}>
                    Copy
                  </button>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="message-row assistant">
              <div className="message-bubble">Typing...</div>
            </div>
          )}
          <div ref={bottomRef} />
        </main>

        {error && <div className="error-banner">{error}</div>}

        <form className="chat-input-bar" onSubmit={sendMessage}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Apna sawal likhein..."
            disabled={loading}
          />
          <button type="submit" disabled={loading || !input.trim()}>
            Send
          </button>
        </form>
      </div>
    </div>
  );
}