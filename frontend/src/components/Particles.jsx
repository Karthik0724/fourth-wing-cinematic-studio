// frontend/src/components/Particles.jsx
// Ambient CSS particle layer. Density and color shift by sceneType.
// Pure CSS animation — no canvas, no JS animation loop.

import { useMemo } from "react";

const SCENE_COLORS = {
  forest:     ["#7EC8A0", "#A8E6CF", "#D4F1E1"],
  outdoor:    ["#7EC8A0", "#FFF176", "#A8E6CF"],
  indoor:     ["#F5A623", "#FFD180", "#FFECB3"],
  night:      ["#2DD4BF", "#80DEEA", "#B2EBF2"],
  underwater: ["#2DD4BF", "#4DD0E1", "#B2EBF2"],
  magic:      ["#F5A623", "#CE93D8", "#2DD4BF"],
};

const DEFAULT_COLORS = ["#F5A623", "#2DD4BF", "#ffffff"];

function randomBetween(min, max) {
  return Math.random() * (max - min) + min;
}

export default function Particles({ sceneType }) {
  const colors = SCENE_COLORS[sceneType] ?? DEFAULT_COLORS;

  const particles = useMemo(() => (
    Array.from({ length: 22 }, (_, i) => ({
      id: i,
      left:     `${randomBetween(2, 98)}%`,
      delay:    `${randomBetween(0, 8)}s`,
      duration: `${randomBetween(6, 14)}s`,
      size:     randomBetween(3, 7),
      color:    colors[i % colors.length],
      opacity:  randomBetween(0.25, 0.6),
    }))
  ), [sceneType]);

  return (
    <div style={{ position: "fixed", inset: 0, pointerEvents: "none", zIndex: 1 }}>
      {particles.map((p) => (
        <div key={p.id} style={{
          position: "absolute",
          left: p.left,
          bottom: "-10px",
          width:  p.size,
          height: p.size,
          borderRadius: "50%",
          background: p.color,
          opacity: p.opacity,
          animation: `floatUp ${p.duration} ${p.delay} ease-in infinite`,
        }} />
      ))}
      <style>{`
        @keyframes floatUp {
          0%   { transform: translateY(0)   scale(1);   opacity: var(--op, 0.4); }
          80%  { opacity: var(--op, 0.4); }
          100% { transform: translateY(-110vh) scale(0.5); opacity: 0; }
        }
      `}</style>
    </div>
  );
}
