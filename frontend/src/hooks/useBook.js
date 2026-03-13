// frontend/src/hooks/useBook.js
import { useState, useEffect } from "react";

export function useBook(bookId) {
  const [book, setBook]       = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  useEffect(() => {
    fetch(`http://localhost:8000/api/book/${bookId}`)
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
      .then((data) => { setBook(data); setLoading(false); })
      .catch((e)   => { setError(e.message); setLoading(false); });
  }, [bookId]);

  return { book, loading, error };
}
