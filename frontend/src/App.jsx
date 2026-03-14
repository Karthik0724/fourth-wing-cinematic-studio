// frontend/src/App.jsx
// Three-screen state machine: upload → progress → viewer
import { useState } from "react";
import UploadScreen   from "./components/UploadScreen";
import ProgressScreen from "./components/ProgressScreen";
import StoryViewer    from "./components/StoryViewer";

export default function App() {
  const [screen, setScreen] = useState("upload");
  const [bookId, setBookId] = useState(null);

  if (screen === "upload") {
    return (
      <UploadScreen
        onUploadComplete={(id) => { setBookId(id); setScreen("progress"); }}
        onOpenBook={(id) => { setBookId(id); setScreen("viewer"); }}
      />
    );
  }

  if (screen === "progress") {
    return (
      <ProgressScreen
        bookId={bookId}
        onComplete={(id) => { setBookId(id); setScreen("viewer"); }}
        onRetry={() => { setBookId(null); setScreen("upload"); }}
      />
    );
  }

  return <StoryViewer bookId={bookId} onBack={() => setScreen("upload")} />;
}
