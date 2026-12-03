import React, { useState, useRef, useEffect, useCallback } from "react";
import { useChatStore } from "../lib/chatStore";
import { useAgent } from "../lib/useAgent";
import { useVoiceCompanion } from "../hooks/useVoiceCompanion";

interface ChatComposerProps {
  onSend?: (text: string, messageId: string, media?: string[]) => void;
}

export default function ChatComposer({ onSend }: ChatComposerProps) {
  const [input, setInput] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [hasMicPermission, setHasMicPermission] = useState(false);
  const { agent, sendMessage } = useAgent();
  const { startListening, stopListening, transcribe, isListening: isListeningForVoice } = useVoiceCompanion();

  // Check mic permission when component mounts
  useEffect(() => {
    const checkMicPermission = async () => {
      try {
        const granted = await navigator.permissions.query({ name: "microphone" as PermissionName });
        setHasMicPermission(granted.state === "granted");
      } catch {
        // Permission API not available, assume no
      }
    };
    checkMicPermission();
  }, []);

  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text) return;
    if (onSend) {
      onSend(text, crypto.randomUUID());
    }
    setInput("");
    // Clear transcript after sending
    setTranscript("");
    setIsRecording(false);
    setIsListening(false);
  }, [input, onSend]);

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleVoiceSend = useCallback(async () => {
    if (!hasMicPermission) {
      // Request mic permission
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      setHasMicPermission(true);
      stream.getTracks().forEach(track => track.stop());
    }

    if (!transcript.trim()) return;

    const text = transcript.trim();
    setTranscript("");
    stopListening();
    setIsRecording(false);

    if (onSend) {
      onSend(text, crypto.randomUUID());
    }
  }, [transcript, onSend, hasMicPermission]);

  return (
    <div className="composer">
      {/* Voice input button */}
      <button
        className={`voice-input-button voice-mic-btn ${isListening || isRecording ? "recording" : "listening"}`}
        onClick={() => {
          if (isListening || isRecording) {
            stopListening();
            setIsRecording(false);
          } else if (hasMicPermission) {
            startListening();
            setIsRecording(true);
          } else {
            // Request mic permission
            navigator.mediaDevices.getUserMedia({ audio: true })
              .then(stream => {
                stream.getTracks().forEach(track => track.stop());
                setHasMicPermission(true);
                startListening();
                setIsRecording(true);
              })
              .catch(err => {
                alert("Microphone permission denied. Please enable mic access in Settings.");
              });
          }
        }}
        title={isRecording ? "Recording..." : isListening ? "Listening..." : hasMicPermission ? "Tap to speak" : "Enable microphone in Settings"}
      >
        {isRecording ? (
          <>
            <span className="recording-dot" />
            <span className="recording-text">Recording...</span>
          </>
        ) : isListening ? (
          <>
            <span className="listening-dot" />
            <span className="listening-text">Listening...</span>
          </>
        ) : hasMicPermission ? (
          <>
            <span className="mic-dot" />
            <span className="mic-text">Tap to speak</span>
          </>
        ) : (
          <>
            <span className="mic-dot" />
            <span className="mic-text">Mic required</span>
          </>
        )}
      </button>

      {/* Transcript display during voice input */}
      {isRecording && transcript && (
        <div className="voice-transcript">
          <p>{transcript}</p>
          <button onClick={handleVoiceSend} className="voice-send-btn">
            Send
          </button>
        </div>
      )}

      {/* Text input */}
      <div className="composer-input-container">
        <textarea
          id="chat-composer"
          className="composer-input"
          placeholder="Message Jarvis..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          rows={1}
          maxLength={4000}
        />
        <div className="composer-actions">
          <button
            className="composer-send-btn"
            onClick={handleSend}
            disabled={!input.trim()}
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
