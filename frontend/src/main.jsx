import React from "react";
import ReactDOM from "react-dom/client";
import StoryViewer from "./components/StoryViewer";
import "./styles/globals.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <StoryViewer bookId="peter_rabbit" />
  </React.StrictMode>
);
