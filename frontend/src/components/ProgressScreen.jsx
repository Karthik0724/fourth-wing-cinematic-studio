// frontend/src/components/ProgressScreen.jsx
import { useEffect } from "react";
import { usePipelineStatus } from "../hooks/usePipelineStatus";

const STEP_LABELS = {
  queued:          "Waiting to start…",
  starting:        "Starting pipeline…",
  character_bible: "Designing characters with AI…",
  reference_image: "Drawing character reference sheet…",
  complete:        "Done!",
};

function formatStep(step, totalPages) {
  if (!step) return "Working…";
  if (step in STEP_LABELS) return STEP_LABELS[step];

  const parts = step.split("_");
  const action = parts[0];
  const pageNum = parseInt(parts[parts.length - 1], 10);
  const ofN = totalPages ? ` of ${totalPages}` : "";

  switch (action) {
    case "image":    return `Drawing illustration ${pageNum}${ofN}…`;
    case "video":    return `Animating page ${pageNum}${ofN}…`;
    case "audio":    return `Recording narration ${pageNum}${ofN}…`;
    case "assemble": return `Finishing page ${pageNum}${ofN}…`;
    default:         return step;
  }
}

function phaseIcon(step) {
  if (!step) return "⚙️";
  if (step === "character_bible") return "🎨";
  if (step === "reference_image") return "🖼️";
  if (step.startsWith("image"))   return "✏️";
  if (step.startsWith("video"))   return "🎬";
  if (step.startsWith("audio"))   return "🎙️";
  if (step.startsWith("assemble")) return "🎞️";
  if (step === "complete")        return "✅";
  return "⚙️";
}

const S = {
  root: {
    position: "fixed", inset: 0,
    background: "#0D1B2A",
    display: "flex", flexDirection: "column",
    alignItems: "center", justifyContent: "center",
    fontFamily: "Nunito, sans-serif",
    padding: 24,
  },
  card: {
    width: "min(440px, 90vw)",
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(245,166,35,0.2)",
    borderRadius: 20,
    padding: "40px 36px",
    textAlign: "center",
  },
  bookTitle: {
    fontSize: 13, fontWeight: 700, color: "rgba(255,255,255,0.4)",
    textTransform: "uppercase", letterSpacing: 1.5,
    margin: "0 0 6px",
  },
  heading: {
    fontSize: 26, fontWeight: 900, color: "#F5A623",
    margin: "0 0 32px",
  },
  icon: { fontSize: 48, marginBottom: 12, display: "block" },
  stepLabel: {
    fontSize: 18, fontWeight: 700, color: "#fff",
    margin: "0 0 24px", minHeight: 28,
  },
  barTrack: {
    height: 8, borderRadius: 8,
    background: "rgba(255,255,255,0.1)",
    overflow: "hidden", marginBottom: 10,
  },
  barFill: (pct) => ({
    height: "100%",
    width: `${Math.max(2, pct * 100)}%`,
    background: "linear-gradient(90deg, #F5A623, #f7c05c)",
    borderRadius: 8,
    transition: "width 0.6s ease",
  }),
  pageCount: {
    fontSize: 13, color: "rgba(255,255,255,0.4)",
    margin: "0 0 28px",
  },
  notice: {
    fontSize: 12, color: "rgba(255,255,255,0.3)",
    margin: "20px 0 0",
    lineHeight: 1.6,
  },
  errorBox: {
    background: "rgba(220,53,69,0.15)",
    border: "1px solid rgba(220,53,69,0.4)",
    borderRadius: 10, padding: "16px",
    color: "#ff8a8a", fontSize: 14,
    marginBottom: 20,
  },
  retryBtn: {
    padding: "12px 28px",
    background: "transparent",
    border: "2px solid #F5A623",
    borderRadius: 10,
    color: "#F5A623", fontSize: 16, fontWeight: 700,
    fontFamily: "Nunito, sans-serif",
    cursor: "pointer",
  },
};

export default function ProgressScreen({ bookId, onComplete, onRetry }) {
  const { status, error: pollError } = usePipelineStatus(bookId);

  useEffect(() => {
    if (status?.status === "complete") {
      // Small delay so the user sees "Done!" briefly
      const t = setTimeout(() => onComplete(bookId), 1200);
      return () => clearTimeout(t);
    }
  }, [status?.status]);

  const isFailed = status?.status === "failed" || pollError;
  const pct = status?.total_pages
    ? status.pages_complete / status.total_pages
    : 0;

  return (
    <div style={S.root}>
      <div style={S.card}>
        <p style={S.bookTitle}>Generating your story</p>
        <h2 style={S.heading}>StoryVerse</h2>

        {isFailed ? (
          <>
            <div style={S.errorBox}>
              <strong>Generation failed</strong><br />
              {status?.error || pollError || "Unknown error. Check the backend logs."}
            </div>
            <button style={S.retryBtn} onClick={onRetry}>← Try Again</button>
          </>
        ) : (
          <>
            <span style={S.icon}>{phaseIcon(status?.current_step)}</span>
            <p style={S.stepLabel}>
              {formatStep(status?.current_step, status?.total_pages)}
            </p>

            <div style={S.barTrack}>
              <div style={S.barFill(pct)} />
            </div>
            <p style={S.pageCount}>
              {status?.pages_complete ?? 0} / {status?.total_pages ?? "?"} pages complete
            </p>

            <p style={S.notice}>
              AI generation takes 10–30 minutes.<br />
              Keep this tab open — progress saves automatically.
            </p>
          </>
        )}
      </div>
    </div>
  );
}
