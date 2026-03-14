// frontend/src/hooks/usePipelineStatus.js
import { useState, useEffect, useRef } from "react";

export function usePipelineStatus(bookId) {
  const [status, setStatus] = useState(null);
  const [error, setError]   = useState(null);
  const intervalRef = useRef(null);

  useEffect(() => {
    if (!bookId) return;

    const poll = async () => {
      try {
        const r = await fetch(`http://localhost:8000/api/books/${bookId}/status`);
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const data = await r.json();
        setStatus(data);
        if (data.status === "complete" || data.status === "failed") {
          clearInterval(intervalRef.current);
        }
      } catch (e) {
        setError(e.message);
        clearInterval(intervalRef.current);
      }
    };

    poll(); // immediate first call, then every 3 s
    intervalRef.current = setInterval(poll, 3000);
    return () => clearInterval(intervalRef.current);
  }, [bookId]);

  return { status, error };
}
