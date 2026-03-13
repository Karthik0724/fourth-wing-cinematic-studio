// frontend/src/components/LoadingScreen.jsx
export default function LoadingScreen() {
  return (
    <div style={{
      position: "fixed", inset: 0, background: "#0D1B2A",
      display: "flex", flexDirection: "column",
      alignItems: "center", justifyContent: "center", gap: 32,
    }}>
      <svg width="80" height="60" viewBox="0 0 80 60">
        <rect x="5"  y="10" width="32" height="40" rx="4" fill="#F5A623" opacity="0.9"/>
        <rect x="43" y="10" width="32" height="40" rx="4" fill="#F5A623" opacity="0.7"/>
        <line x1="40" y1="10" x2="40" y2="50" stroke="#0D1B2A" strokeWidth="2"/>
        <line x1="10" y1="22" x2="32" y2="22" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
        <line x1="10" y1="30" x2="32" y2="30" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
        <line x1="10" y1="38" x2="28" y2="38" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
        <line x1="48" y1="22" x2="70" y2="22" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
        <line x1="48" y1="30" x2="70" y2="30" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
        <line x1="48" y1="38" x2="66" y2="38" stroke="#0D1B2A" strokeWidth="1.5" opacity="0.5"/>
      </svg>
      <p style={{
        fontFamily: "Nunito, sans-serif", fontSize: 22,
        color: "#F5A623", fontWeight: 700,
        textShadow: "0 2px 12px rgba(0,0,0,0.6)",
        animation: "pulse 1.8s ease-in-out infinite",
      }}>
        Bringing your story to life...
      </p>
      <style>{`@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }`}</style>
    </div>
  );
}
