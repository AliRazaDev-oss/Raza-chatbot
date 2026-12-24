import { useEffect, useRef, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const THEME_KEY = "raza_theme";

function getInitialTheme() {
  try {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {}
  return "dark";
}

const INITIAL_MESSAGES = [
  { id: "welcome", role: "assistant", content: "Assalam-o-Alaikum! Main Razaweb AI Chatbot hoon. Aaj main aapki kya madad kar sakta hoon?" },
];

export default function App() {
  const [theme, setTheme] = useState(getInitialTheme);
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try { localStorage.setItem(THEME_KEY, theme); } catch {}
  }, [theme]);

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
      const history = nextMessages.filter((m) => m.id !== "welcome").slice(-10).map(({ role, content }) => ({ role, content }));
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history }),
      });
      if (!response.ok) throw new Error(`Server error (${response.status})`);
      const data = await response.json();
      setMessages((prev) => [...prev, { id: crypto.randomUUID(), role: "assistant", content: data.reply || "Koi jawab nahi mila." }]);
    } catch (err) {
      setError(err instanceof TypeError ? `Backend se connect nahi ho saka (${API_BASE_URL}).` : err.message);
    } finally {
      setLoading(false);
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
          <div className="header-actions">
            <button type="button" className="clear-btn" onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}>
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </button>
            <button type="button" className="clear-btn" onClick={() => { setMessages(INITIAL_MESSAGES); setError(""); }}>
              Clear
            </button>
          </div>
        </header>

        <main className="chat-messages">
          {messages.map((m) => (
            <div key={m.id} className={`message-row ${m.role}`}>
              <div className="message-bubble">
                <div>{m.content}</div>
                {m.role === "assistant" && (
                  <button type="button" className="copy-btn" onClick={() => navigator.clipboard?.writeText(m.content).catch(() => {})}>
                    Copy
                  </button>
                )}
              </div>
            </div>
          ))}
          {loading && <div className="message-row assistant"><div className="message-bubble">Typing...</div></div>}
          <div ref={bottomRef} />
        </main>

        {error && <div className="error-banner">{error}</div>}

        <form className="chat-input-bar" onSubmit={sendMessage}>
          <input type="text" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Apna sawal likhein..." disabled={loading} />
          <button type="submit" disabled={loading || !input.trim()}>Send</button>
        </form>
      </div>
    </div>
  );
}