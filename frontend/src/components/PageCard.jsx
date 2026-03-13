// frontend/src/components/PageCard.jsx
import { useRef, useEffect } from "react";

export default function PageCard({ page, muted, onVideoEnd }) {
  const videoRef = useRef(null);
  useEffect(() => {
    if (videoRef.current) videoRef.current.muted = muted;
  }, [muted]);

  return (
    <div style={{
      width: "100%", height: "100%", borderRadius: 24,
      border: "2px solid #F5A623",
      boxShadow: "0 0 60px rgba(245,166,35,0.3), 0 24px 48px rgba(0,0,0,0.7)",
      overflow: "hidden", position: "relative",
      background: page?.background_color ?? "#1a1a2e",
    }}>
      {page?.video_url && (
        <video ref={videoRef}
          src={`http://localhost:8000${page.video_url}`}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
          autoPlay loop playsInline onEnded={onVideoEnd} />
      )}
      {/* Gradient backdrop for text legibility */}
      <div style={{
        position: "absolute", bottom: 0, left: 0, right: 0, height: "38%",
        background: "linear-gradient(transparent, rgba(0,0,0,0.88))",
      }} />
      {/* Page text overlay */}
      <div style={{
        position: "absolute", bottom: 18, left: 18, right: 18,
        fontFamily: "Nunito, sans-serif", fontSize: 19, fontWeight: 700,
        color: "#fff", textShadow: "0 2px 8px rgba(0,0,0,0.9)",
        lineHeight: 1.5, maxHeight: "30%", overflow: "hidden",
      }}>
        {page?.page_text}
      </div>
    </div>
  );
}
