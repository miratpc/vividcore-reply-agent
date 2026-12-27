import { useState, useEffect } from "react";
import axios from "axios";

const API = "http://localhost:8000";

function App() {
  const [pendingReplies, setPendingReplies] = useState([]);
  const [examples, setExamples] = useState([]);
  const [stats, setStats] = useState({});
  const [activeTab, setActiveTab] = useState("replies");
  const [newExample, setNewExample] = useState({
    content: "",
    like_count: 0,
    category: "pop_culture",
    source_tweet_context: ""
  });
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [repliesRes, examplesRes, statsRes] = await Promise.all([
        axios.get(`${API}/replies/pending`),
        axios.get(`${API}/examples`),
        axios.get(`${API}/stats`)
      ]);
      setPendingReplies(repliesRes.data);
      setExamples(examplesRes.data);
      setStats(statsRes.data);
    } catch (e) {
      console.error(e);
    }
  };

  const handleAction = async (id, action) => {
    await axios.post(`${API}/replies/action`, { reply_id: id, action });
    fetchData();
  };

  const handleCopyAndOpen = (reply) => {
    navigator.clipboard.writeText(reply.reply_text);
    window.open(reply.monitored_tweets?.tweet_url, "_blank");
    setMessage("📋 Kopyalandı! Twitter'da yapıştır ve gönder.");
    setTimeout(() => setMessage(""), 4000);
  };

  const handleAddExample = async () => {
    if (!newExample.content) return;
    try {
      await axios.post(`${API}/examples/add`, newExample);
      setMessage("✅ Örnek eklendi!");
      setNewExample({ content: "", like_count: 0, category: "pop_culture", source_tweet_context: "" });
      fetchData();
      setTimeout(() => setMessage(""), 3000);
    } catch (e) {
      setMessage("❌ Hata oluştu!");
    }
  };

  return (
    <div style={{ fontFamily: "sans-serif", maxWidth: 900, margin: "0 auto", padding: 24 }}>
      <h1 style={{ fontSize: 22, fontWeight: 600, marginBottom: 8 }}>VividCore Reply Agent</h1>

      {message && (
        <div style={{ marginBottom: 16, padding: "8px 12px", background: "#eef6ff", borderRadius: 6, fontSize: 13 }}>
          {message}
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
        {[
          { label: "Bekleyen", value: stats.pending_replies || 0 },
          { label: "Onaylanan", value: stats.approved_replies || 0 },
          { label: "Örnekler", value: stats.total_examples || 0 },
          { label: "Hedef Hesap", value: stats.active_targets || 0 },
        ].map(s => (
          <div key={s.label} style={{ background: "#f5f5f5", borderRadius: 8, padding: "12px 16px" }}>
            <div style={{ fontSize: 12, color: "#666" }}>{s.label}</div>
            <div style={{ fontSize: 24, fontWeight: 600 }}>{s.value}</div>
          </div>
        ))}
      </div>

      <div style={{ display: "flex", gap: 8, marginBottom: 20 }}>
        {["replies", "examples"].map(tab => (
          <button key={tab} onClick={() => setActiveTab(tab)}
            style={{ padding: "8px 20px", borderRadius: 6, border: "1px solid #ddd",
              background: activeTab === tab ? "#000" : "#fff",
              color: activeTab === tab ? "#fff" : "#000", cursor: "pointer" }}>
            {tab === "replies" ? "Reply Onayla" : "Örnek Ekle"}
          </button>
        ))}
        <button onClick={fetchData}
          style={{ padding: "8px 16px", borderRadius: 6, border: "1px solid #ddd", cursor: "pointer" }}>
          Yenile
        </button>
      </div>

      {activeTab === "replies" && (
        <div>
          {pendingReplies.length === 0 && (
            <p style={{ color: "#888" }}>Bekleyen reply yok. Scraper'ı çalıştır!</p>
          )}
          {pendingReplies.map(reply => (
            <div key={reply.id} style={{ border: "1px solid #eee", borderRadius: 8, padding: 16, marginBottom: 12 }}>
              <div style={{ fontSize: 12, color: "#888", marginBottom: 6 }}>
                {reply.monitored_tweets?.account_handle} •{" "}
                <a href={reply.monitored_tweets?.tweet_url} target="_blank" rel="noreferrer">tweet</a>
              </div>
              <div style={{ background: "#f9f9f9", borderRadius: 6, padding: 10, marginBottom: 8, fontSize: 13 }}>
                {reply.monitored_tweets?.content?.slice(0, 150)}...
              </div>
              <div style={{ fontWeight: 500, marginBottom: 10 }}>{reply.reply_text}</div>
              <div style={{ display: "flex", gap: 8 }}>
                <button onClick={() => handleCopyAndOpen(reply)}
                  style={{ padding: "6px 16px", background: "#000", color: "#fff",
                    border: "none", borderRadius: 6, cursor: "pointer" }}>
                  Kopyala & Twitter'ı Aç 📋
                </button>
                <button onClick={() => handleAction(reply.id, "approve")}
                  style={{ padding: "6px 16px", background: "#fff", color: "#000",
                    border: "1px solid #ddd", borderRadius: 6, cursor: "pointer" }}>
                  İşaretle: Gönderildi ✓
                </button>
                <button onClick={() => handleAction(reply.id, "reject")}
                  style={{ padding: "6px 16px", background: "#fff", color: "#000",
                    border: "1px solid #ddd", borderRadius: 6, cursor: "pointer" }}>
                  Reddet ✗
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {activeTab === "examples" && (
        <div>
          <div style={{ border: "1px solid #eee", borderRadius: 8, padding: 16, marginBottom: 20 }}>
            <h3 style={{ margin: "0 0 12px", fontSize: 16 }}>Yeni Örnek Ekle</h3>
            <textarea
              placeholder="Tutan reply metnini buraya yaz..."
              value={newExample.content}
              onChange={e => setNewExample({ ...newExample, content: e.target.value })}
              style={{ width: "100%", height: 80, padding: 8, borderRadius: 6, border: "1px solid #ddd",
                marginBottom: 8, boxSizing: "border-box", resize: "vertical" }}
            />
            <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
              <input type="number" placeholder="Like sayısı"
                value={newExample.like_count}
                onChange={e => setNewExample({ ...newExample, like_count: parseInt(e.target.value) || 0 })}
                style={{ padding: 8, borderRadius: 6, border: "1px solid #ddd", width: 120 }}
              />
              <select value={newExample.category}
                onChange={e => setNewExample({ ...newExample, category: e.target.value })}
                style={{ padding: 8, borderRadius: 6, border: "1px solid #ddd", flex: 1 }}>
                <option value="pop_culture">Pop Kültür</option>
                <option value="music">Müzik</option>
                <option value="film">Film</option>
                <option value="tv">Dizi</option>
                <option value="ai">AI</option>
                <option value="celebrity">Ünlü</option>
              </select>
            </div>
            <input placeholder="Kaynak tweet (opsiyonel)"
              value={newExample.source_tweet_context}
              onChange={e => setNewExample({ ...newExample, source_tweet_context: e.target.value })}
              style={{ width: "100%", padding: 8, borderRadius: 6, border: "1px solid #ddd",
                marginBottom: 8, boxSizing: "border-box" }}
            />
            <button onClick={handleAddExample}
              style={{ padding: "8px 20px", background: "#000", color: "#fff",
                border: "none", borderRadius: 6, cursor: "pointer" }}>
              Ekle
            </button>
          </div>

          <h3 style={{ fontSize: 16, marginBottom: 12 }}>Mevcut Örnekler ({examples.length})</h3>
          {examples.map(ex => (
            <div key={ex.id} style={{ border: "1px solid #eee", borderRadius: 8, padding: 12, marginBottom: 8 }}>
              <div style={{ marginBottom: 4 }}>{ex.content}</div>
              <div style={{ fontSize: 12, color: "#888" }}>
                {ex.like_count} like • {ex.category}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default App;
