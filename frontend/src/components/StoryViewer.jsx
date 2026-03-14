// frontend/src/components/StoryViewer.jsx
import { useState, useRef, useEffect } from "react";
import { AnimatePresence, motion } from "framer-motion";
import PageCard from "./PageCard";
import PageDots from "./PageDots";
import Particles from "./Particles";
import SoundButton from "./SoundButton";
import LoadingScreen from "./LoadingScreen";
import { useBook } from "../hooks/useBook";
import { useAmbientAudio } from "../hooks/useAmbientAudio";

const FLIP_VARIANTS = {
  enter: (dir) => ({ rotateY: dir > 0 ? 90 : -90, opacity: 0 }),
  center: { rotateY: 0, opacity: 1, transition: { duration: 0.4, ease: "easeOut" } },
  exit:  (dir) => ({ rotateY: dir > 0 ? -90 : 90, opacity: 0, transition: { duration: 0.3 } }),
};

export default function StoryViewer({ bookId = "peter_rabbit", onBack }) {
  const { book, loading, error } = useBook(bookId);
  const [pageIndex, setPageIndex] = useState(0);
  const [direction, setDirection] = useState(1);
  const [muted, setMuted] = useState(false);
  const pageTurnRef = useRef(null);

  const currentPage = book?.pages[pageIndex];
  useAmbientAudio(currentPage?.scene_type, muted);

  const goToPage = (index) => {
    if (!book || index < 0 || index >= book.pages.length) return;
    setDirection(index > pageIndex ? 1 : -1);
    pageTurnRef.current?.play().catch(() => {});
    setPageIndex(index);
  };

  useEffect(() => {
    const handler = (e) => {
      if (e.key === "ArrowRight") goToPage(pageIndex + 1);
      if (e.key === "ArrowLeft")  goToPage(pageIndex - 1);
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [pageIndex, book]);

  if (loading) return <LoadingScreen />;
  if (error) return (
    <div style={{ color: "#fff", fontFamily: "Nunito", fontSize: 22, textAlign: "center", paddingTop: 100 }}>
      Could not load story. Is the backend running on localhost:8000?
    </div>
  );

  return (
    <div style={{
      position: "fixed", inset: 0, background: "#0D1B2A",
      display: "flex", flexDirection: "column",
      alignItems: "center", justifyContent: "center", overflow: "hidden",
    }}>
      <Particles sceneType={currentPage?.scene_type} />

      {/* Book title */}
      <h1 style={{
        position: "absolute", top: 20, zIndex: 20,
        fontFamily: "Nunito, sans-serif", fontSize: 22, fontWeight: 800,
        color: "#F5A623", textShadow: "0 2px 12px rgba(0,0,0,0.7)",
        letterSpacing: 1, margin: 0,
      }}>
        {book?.title}
      </h1>

      <SoundButton muted={muted} onToggle={() => setMuted((m) => !m)} />

      {onBack && (
        <button onClick={onBack} style={{
          position: "absolute", top: 20, left: 20, zIndex: 20,
          background: "rgba(0,0,0,0.4)", border: "1px solid rgba(255,255,255,0.2)",
          borderRadius: 8, padding: "6px 14px",
          color: "rgba(255,255,255,0.7)", fontSize: 13, fontFamily: "Nunito, sans-serif",
          cursor: "pointer",
        }}>← Library</button>
      )}

      {/* Left tap zone */}
      <button onClick={() => goToPage(pageIndex - 1)}
        style={{
          position: "absolute", left: 0, top: 0, width: "25%", height: "100%",
          zIndex: 10, background: "transparent", border: "none", cursor: "pointer",
          display: "flex", alignItems: "center", paddingLeft: 16,
        }}
        aria-label="Previous page">
        {pageIndex > 0 && (
          <span style={{ fontSize: 64, color: "rgba(255,255,255,0.35)" }}>‹</span>
        )}
      </button>

      {/* Page flip container */}
      <div style={{ perspective: "1200px", width: "min(88vw, 640px)", height: "min(66vh, 480px)" }}>
        <AnimatePresence mode="wait" custom={direction}>
          <motion.div key={pageIndex} custom={direction}
            variants={FLIP_VARIANTS} initial="enter" animate="center" exit="exit"
            style={{ width: "100%", height: "100%" }}>
            <PageCard page={currentPage} muted={muted}
              onVideoEnd={() => goToPage(pageIndex + 1)} />
          </motion.div>
        </AnimatePresence>
      </div>

      {/* Right tap zone */}
      <button onClick={() => goToPage(pageIndex + 1)}
        style={{
          position: "absolute", right: 0, top: 0, width: "25%", height: "100%",
          zIndex: 10, background: "transparent", border: "none", cursor: "pointer",
          display: "flex", alignItems: "center", justifyContent: "flex-end", paddingRight: 16,
        }}
        aria-label="Next page">
        {pageIndex < (book?.pages.length ?? 1) - 1 && (
          <span style={{ fontSize: 64, color: "rgba(255,255,255,0.35)" }}>›</span>
        )}
      </button>

      {/* Page dots */}
      <div style={{ position: "absolute", bottom: 24, zIndex: 20 }}>
        <PageDots total={book?.pages.length ?? 0} current={pageIndex} onSelect={goToPage} />
      </div>

      <audio ref={pageTurnRef} src="/assets/sounds/page_turn.mp3" preload="auto" />
    </div>
  );
}
