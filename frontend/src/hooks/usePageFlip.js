// frontend/src/hooks/usePageFlip.js
// Framer Motion page-flip transition variants.
// Exported for reuse if the transition needs to be applied outside StoryViewer.

export const FLIP_VARIANTS = {
  enter: (dir) => ({ rotateY: dir > 0 ? 90 : -90, opacity: 0 }),
  center: {
    rotateY: 0,
    opacity: 1,
    transition: { duration: 0.4, ease: "easeOut" },
  },
  exit: (dir) => ({
    rotateY: dir > 0 ? -90 : 90,
    opacity: 0,
    transition: { duration: 0.3 },
  }),
};
