import { useState, useCallback, useRef, useEffect } from "react";

// Types
export interface VoiceCompanionState {
  isListening: boolean;
  isRecording: boolean;
  hasMicPermission: boolean;
  isSupported: boolean;
}

// Check if the device supports voice API
export function useVoiceCompanion() {
  const [state, setState] = useState<VoiceCompanionState>({
    isListening: false,
    isRecording: false,
    hasMicPermission: false,
    isSupported: false,
  });
  const [transcript, setTranscript] = useState<string>("");

  const recognitionRef = useRef<any>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Check browser support
  const checkSupport = useCallback(() => {
    const supported = !!(window as any).SpeechRecognition || !!(window as any).webkitSpeechRecognition || !navigator.mediaDevices;
    setState(prev => ({ ...prev, isSupported: supported }));
    return supported;
  }, []);

  // Load support on mount
  useEffect(() => {
    checkSupport();
  }, [checkSupport]);

  // Start listening via Web Speech API
  const startListening = useCallback(() => {
    if (!checkSupport()) {
      // Fallback: request mic permission
      requestMicPermission().then(granted => {
        if (granted) {
          setState(prev => ({ ...prev, hasMicPermission: true, isListening: true }));
          // For now, just simulate recognition
          recognizeVoice();
        }
      });
      return;
    }

    if (recognitionRef.current) {
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onstart = () => {
      setState(prev => ({ ...prev, isListening: true, isRecording: false }));
    };

    recognition.onresult = (event: any) => {
      let interim = "";
      let final = "";

      for (let i = 0; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          final += event.results[i][0].transcript;
        } else {
          interim += event.results[i][0].transcript;
        }
      }

      setTranscript(final);
      setState(prev => ({ ...prev, isListening: true }));
    };

    recognition.onerror = (event: any) => {
      setState(prev => ({ ...prev, isListening: false }));
      console.error("Speech recognition error:", event.error);
    };

    recognition.onend = () => {
      if (!state.isRecording) {
        setState(prev => ({ ...prev, isListening: false }));
      }
    };

    recognitionRef.current = recognition;
    recognition.start();

    setState(prev => ({ ...prev, isListening: true, isRecording: false }));
  }, [state.isRecording]);

  // Stop listening
  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }
    setState(prev => ({ ...prev, isListening: false, isRecording: false }));
  }, []);

  // Recognize voice from mic
  const recognizeVoice = useCallback(() => {
    if (!checkSupport()) {
      // Simulated recognition
      // In production, this would use mic + STT
      setTimeout(() => {
        const simulated = ["Okay, I'm listening.", "I hear you.", "Go ahead, I'll respond."];
        const msg = simulated[Math.floor(Math.random() * simulated.length)];
        setTranscript(msg);
      }, 1000);
    }
  }, [checkSupport]);

  // Request mic permission
  const requestMicPermission = useCallback(async (): Promise<boolean> => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
      setState(prev => ({ ...prev, hasMicPermission: true }));
      return true;
    } catch (err) {
      setState(prev => ({ ...prev, hasMicPermission: false }));
      return false;
    }
  }, []);

  // Stop recording
  const stopRecording = useCallback(() => {
    stopListening();
    setState(prev => ({ ...prev, isRecording: false }));
  }, [stopListening]);

  // Toggle listening
  const toggleListening = useCallback(() => {
    if (state.isListening) {
      stopListening();
    } else if (state.hasMicPermission) {
      startListening();
    } else {
      requestMicPermission().then(granted => {
        if (granted) {
          startListening();
        }
      });
    }
  }, [state.hasMicPermission, startListening, stopListening, requestMicPermission]);

  return {
    ...state,
    startListening,
    stopListening,
    toggleListening,
    stopRecording,
    requestMicPermission,
    transcribe: recognizeVoice,
  };
}

// Hook for checking voice support
export function useVoiceSupport() {
  const [supported, setSupported] = useState(false);

  useEffect(() => {
    setSupported(
      !((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition || navigator.mediaDevices)
    );
  }, []);

  return { supported };
}
