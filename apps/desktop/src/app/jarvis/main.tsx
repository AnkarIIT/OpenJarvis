import * as React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router";
import { ChatStoreProvider } from "./lib/chatStore";
import { useAgent } from "./lib/useAgent";
import { useVoiceCompanion } from "./hooks/useVoiceCompanion";
import ChatApp from "./chat/ChatApp";

// Check for microphone support on mount
const checkMicSupport = () => {
  const supported = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
  if (!supported) {
    console.warn("Microphone not supported by this browser. Voice features may be limited.");
  }
};

checkMicSupport();

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <BrowserRouter>
      <ChatStoreProvider>
        <ChatApp />
      </ChatStoreProvider>
    </BrowserRouter>
  </React.StrictMode>
);
