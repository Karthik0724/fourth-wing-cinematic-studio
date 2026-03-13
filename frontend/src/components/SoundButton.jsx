// frontend/src/components/SoundButton.jsx
// Mute/unmute toggle. Positioned top-right, large enough for child tap targets.

export default function SoundButton({ muted, onToggle }) {
  return (
    <button
      onClick={onToggle}
      aria-label={muted ? "Unmute" : "Mute"}
      style={{
        position: "absolute", top: 16, right: 16, zIndex: 30,
        width: 44, height: 44, borderRadius: "50%",
        background: "rgba(255,255,255,0.12)",
        border: "1.5px solid rgba(255,255,255,0.25)",
        cursor: "pointer",
        display: "flex", alignItems: "center", justifyContent: "center",
        fontSize: 20,
        transition: "background 0.2s",
      }}
    >
      {muted ? "🔇" : "🔊"}
    </button>
  );
}
