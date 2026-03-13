// frontend/src/components/PageDots.jsx
export default function PageDots({ total, current, onSelect }) {
  return (
    <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
      {Array.from({ length: total }, (_, i) => (
        <button key={i} onClick={() => onSelect(i)}
          style={{
            width: i === current ? 28 : 10, height: 10, borderRadius: 5,
            background: i === current ? "#F5A623" : "rgba(255,255,255,0.3)",
            border: "none", cursor: "pointer",
            transition: "all 0.3s ease", padding: 0,
          }}
          aria-label={`Page ${i + 1}`} />
      ))}
    </div>
  );
}
