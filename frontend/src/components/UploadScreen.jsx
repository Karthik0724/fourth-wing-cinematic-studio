// frontend/src/components/UploadScreen.jsx
import { useState, useRef } from "react";

const API = "http://localhost:8000";

const STYLES = {
  root: {
    position: "fixed", inset: 0,
    background: "#0D1B2A",
    display: "flex", flexDirection: "column",
    alignItems: "center", justifyContent: "center",
    fontFamily: "Nunito, sans-serif",
    padding: 24,
  },
  title: {
    fontSize: 36, fontWeight: 900, color: "#F5A623",
    textShadow: "0 2px 16px rgba(245,166,35,0.5)",
    margin: "0 0 8px",
    letterSpacing: 1,
  },
  subtitle: {
    fontSize: 16, color: "rgba(255,255,255,0.55)",
    margin: "0 0 40px",
  },
  card: {
    width: "min(480px, 92vw)",
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(245,166,35,0.2)",
    borderRadius: 20,
    padding: "36px 32px",
    display: "flex", flexDirection: "column", gap: 20,
  },
  label: {
    fontSize: 13, fontWeight: 700, color: "rgba(255,255,255,0.6)",
    textTransform: "uppercase", letterSpacing: 1,
    marginBottom: 6, display: "block",
  },
  input: {
    width: "100%", boxSizing: "border-box",
    padding: "12px 16px",
    background: "rgba(255,255,255,0.07)",
    border: "1.5px solid rgba(245,166,35,0.3)",
    borderRadius: 10,
    color: "#fff", fontSize: 16,
    fontFamily: "Nunito, sans-serif",
    outline: "none",
  },
  dropZone: (dragging, hasFile) => ({
    border: `2px dashed ${dragging ? "#F5A623" : hasFile ? "#5cb85c" : "rgba(245,166,35,0.4)"}`,
    borderRadius: 12,
    padding: "28px 20px",
    textAlign: "center",
    cursor: "pointer",
    transition: "border-color 0.2s, background 0.2s",
    background: dragging ? "rgba(245,166,35,0.06)" : hasFile ? "rgba(92,184,92,0.06)" : "transparent",
  }),
  dropIcon: { fontSize: 36, marginBottom: 8 },
  dropText: (hasFile) => ({
    fontSize: 15,
    color: hasFile ? "#7ed67e" : "rgba(255,255,255,0.6)",
    margin: 0,
  }),
  fileHint: {
    fontSize: 12, color: "rgba(255,255,255,0.35)", marginTop: 6,
  },
  button: (disabled) => ({
    width: "100%",
    padding: "14px",
    background: disabled ? "rgba(245,166,35,0.2)" : "#F5A623",
    border: "none", borderRadius: 12,
    color: disabled ? "rgba(255,255,255,0.4)" : "#0D1B2A",
    fontSize: 17, fontWeight: 800,
    fontFamily: "Nunito, sans-serif",
    cursor: disabled ? "not-allowed" : "pointer",
    transition: "background 0.2s, transform 0.1s",
    letterSpacing: 0.5,
  }),
  error: {
    background: "rgba(220,53,69,0.15)",
    border: "1px solid rgba(220,53,69,0.4)",
    borderRadius: 10, padding: "12px 16px",
    color: "#ff8a8a", fontSize: 14,
  },
};

export default function UploadScreen({ onUploadComplete, onOpenBook }) {
  const [title, setTitle]         = useState("");
  const [file, setFile]           = useState(null);
  const [dragging, setDragging]   = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError]         = useState(null);
  const [books, setBooks]         = useState([]);
  const inputRef = useRef(null);

  useState(() => {
    fetch(`${API}/api/books`)
      .then(r => r.json())
      .then(d => setBooks(d.books ?? []))
      .catch(() => {});
  }, []);

  const acceptFile = (f) => {
    if (!f) return;
    const ok = f.name.toLowerCase().endsWith(".pdf") || f.name.toLowerCase().endsWith(".txt");
    if (!ok) { setError("Only PDF or TXT files are accepted."); return; }
    setError(null);
    setFile(f);
    // Pre-fill title from filename if blank
    if (!title.trim()) {
      setTitle(f.name.replace(/\.(pdf|txt)$/i, "").replace(/[-_]/g, " "));
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    acceptFile(e.dataTransfer.files[0]);
  };

  const handleSubmit = async () => {
    if (!file || !title.trim() || submitting) return;
    setSubmitting(true);
    setError(null);

    try {
      const form = new FormData();
      form.append("file", file);
      form.append("title", title.trim());

      const uploadRes = await fetch(`${API}/api/upload`, { method: "POST", body: form });
      if (!uploadRes.ok) {
        const data = await uploadRes.json().catch(() => ({}));
        throw new Error(data.detail ?? `Upload failed (${uploadRes.status})`);
      }
      const { book_id } = await uploadRes.json();

      const genRes = await fetch(`${API}/api/books/${book_id}/generate`, { method: "POST" });
      if (!genRes.ok) {
        const data = await genRes.json().catch(() => ({}));
        throw new Error(data.detail ?? `Could not start generation (${genRes.status})`);
      }

      onUploadComplete(book_id);
    } catch (e) {
      setError(e.message);
      setSubmitting(false);
    }
  };

  const canSubmit = file && title.trim() && !submitting;

  return (
    <div style={STYLES.root}>
      <h1 style={STYLES.title}>StoryVerse</h1>
      <p style={STYLES.subtitle}>Upload a children's storybook and watch it come alive</p>

      <div style={STYLES.card}>
        {/* Title input */}
        <div>
          <label style={STYLES.label}>Story Title</label>
          <input
            style={STYLES.input}
            placeholder="e.g. The Hungry Caterpillar"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && canSubmit && handleSubmit()}
          />
        </div>

        {/* Drop zone */}
        <div>
          <label style={STYLES.label}>Upload File</label>
          <div
            style={STYLES.dropZone(dragging, !!file)}
            onClick={() => inputRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
          >
            <div style={STYLES.dropIcon}>{file ? "📖" : "📂"}</div>
            <p style={STYLES.dropText(!!file)}>
              {file ? file.name : "Drop your PDF or TXT here, or click to browse"}
            </p>
            <p style={STYLES.fileHint}>PDF or TXT · max 10 pages will be used</p>
          </div>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.txt"
            style={{ display: "none" }}
            onChange={(e) => acceptFile(e.target.files[0])}
          />
        </div>

        {error && <div style={STYLES.error}>{error}</div>}

        <button
          style={STYLES.button(!canSubmit)}
          disabled={!canSubmit}
          onClick={handleSubmit}
        >
          {submitting ? "Starting…" : "✨ Generate Story"}
        </button>
      </div>

      {/* Already-generated books */}
      {books.length > 0 && (
        <div style={{ marginTop: 32, width: "min(480px, 92vw)" }}>
          <p style={{ ...STYLES.label, marginBottom: 10, display: "block" }}>
            Or open a generated book
          </p>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {books.map(id => (
              <button key={id} onClick={() => onOpenBook(id)}
                style={{
                  background: "rgba(255,255,255,0.05)",
                  border: "1px solid rgba(245,166,35,0.25)",
                  borderRadius: 10, padding: "10px 16px",
                  color: "#F5A623", fontSize: 14, fontWeight: 700,
                  fontFamily: "Nunito, sans-serif",
                  cursor: "pointer", textAlign: "left",
                  transition: "background 0.15s",
                }}>
                📖 {id}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
