// frontend/src/hooks/useAmbientAudio.js
// Manages ambient background audio using Howler.js.
// Volume: 12%. Crossfade duration: 1.5 seconds between scene types.

import { useEffect, useRef } from "react";
import { Howl } from "howler";

const SCENE_AUDIO_MAP = {
  forest:     "/assets/sounds/forest.mp3",
  outdoor:    "/assets/sounds/forest.mp3",
  indoor:     "/assets/sounds/indoor.mp3",
  night:      "/assets/sounds/night.mp3",
  underwater: "/assets/sounds/indoor.mp3",
  magic:      "/assets/sounds/magic.mp3",
};

const VOLUME  = 0.12;
const FADE_MS = 1500;

export function useAmbientAudio(sceneType, muted) {
  const howlRef    = useRef(null);
  const currentSrc = useRef(null);

  useEffect(() => {
    const src = SCENE_AUDIO_MAP[sceneType] ?? SCENE_AUDIO_MAP.forest;

    if (src === currentSrc.current) {
      howlRef.current?.mute(muted);
      return;
    }

    // Fade out previous track
    if (howlRef.current) {
      const old = howlRef.current;
      old.fade(VOLUME, 0, FADE_MS);
      setTimeout(() => old.unload(), FADE_MS + 100);
    }

    // Fade in new track
    currentSrc.current = src;
    const howl = new Howl({ src: [src], loop: true, volume: 0 });
    howl.play();
    howl.fade(0, muted ? 0 : VOLUME, FADE_MS);
    howlRef.current = howl;

    return () => { howl.fade(VOLUME, 0, FADE_MS); };
  }, [sceneType, muted]);
}
