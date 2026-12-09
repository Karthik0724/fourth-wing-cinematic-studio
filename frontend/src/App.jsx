import { useState } from "react";
import ProjectsDashboard from "./components/ProjectsDashboard";
import ProgressScreen from "./components/ProgressScreen";
import StoryViewer from "./components/StoryViewer";

export default function App() {
  const [legacyBookId, setLegacyBookId] = useState(null);
  const [legacyScreen, setLegacyScreen] = useState(null);

  if (legacyScreen === "progress") {
    return (
      <ProgressScreen
        bookId={legacyBookId}
        onComplete={(id) => { setLegacyBookId(id); setLegacyScreen("viewer"); }}
        onRetry={() => { setLegacyBookId(null); setLegacyScreen(null); }}
      />
    );
  }

  if (legacyScreen === "viewer") {
    return <StoryViewer bookId={legacyBookId} onBack={() => setLegacyScreen(null)} />;
  }

  return (
    <ProjectsDashboard
      onOpenLegacyGenerator={() => {
        // The original upload flow remains available from the dashboard.
        setLegacyScreen("upload");
      }}
      onLegacyUploadComplete={(id) => {
        setLegacyBookId(id);
        setLegacyScreen("progress");
      }}
    />
  );
}
