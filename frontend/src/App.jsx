import { useState } from "react";
import ProjectsDashboard from "./components/ProjectsDashboard";
import UploadScreen from "./components/UploadScreen";
import ProgressScreen from "./components/ProgressScreen";
import StoryViewer from "./components/StoryViewer";
export default function App() {
  const [legacyScreen,setLegacyScreen]=useState(null);
  const [bookId,setBookId]=useState(null);
  if(legacyScreen==="upload") return <UploadScreen onUploadComplete={id=>{setBookId(id);setLegacyScreen("progress");}} onOpenBook={id=>{setBookId(id);setLegacyScreen("viewer");}}/>;
  if(legacyScreen==="progress") return <ProgressScreen bookId={bookId} onComplete={id=>{setBookId(id);setLegacyScreen("viewer");}} onRetry={()=>{setBookId(null);setLegacyScreen("upload");}}/>;
  if(legacyScreen==="viewer") return <StoryViewer bookId={bookId} onBack={()=>setLegacyScreen(null)}/>;
  return <ProjectsDashboard onOpenLegacyGenerator={()=>setLegacyScreen("upload")}/>;
}