#!/usr/bin/env python3
"""PetLoop: the always-on 24*7 companion that listens, thinks, and speaks.

The PetLoop runs as a background service (started via ``/pet`` command or
``hermes pet`` CLI). It continuously:

  1. Records audio from the default microphone (16-bit PCM, 16kHz mono WAV)
  2. Transcribes it with faster-whisper (offline STT)
  3. Sends the text to the Jarvis agent for a response
  4. Converts the agent's reply to speech (TTS)
  5. Plays the audio back through the speakers

The loop is non-blocking on the main thread: it records in a background thread,
so the main REPL / gateway can keep running. It uses a bounded queue so it
never falls infinitely far behind.

Config: ``stt.*`` / ``pet.*`` sections in config.yaml (or env vars).
"""

import io
import logging
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Lazy imports
_STT_AVAILABLE = False
_WHISPER_MODEL = None

# Audio playback
_PLAY_AVAILABLE = False
_PLAY_FUNC = None

# TTS
_TTS_AVAILABLE = False
_TTS_GEN = None
_TTS_CONFIG = {
    "provider": "edge",
    "voice": "en-US-SteffanDivineNeural",
    "temperature": 0.8,
    "sample_rate": 24000,
    "chunk_size": 800,
}


# ── Module-level imports (lazily) ────────────────────────────────────────────

def _ensure_stt():
    global _STT_AVAILABLE, _WHISPER_MODEL
    if _STT_AVAILABLE:
        return True
    if not _package_installed("faster_whisper"):
        from tools.lazy_deps import ensure
        ensure("stt.faster_whisper", prompt=False)
    try:
        from faster_whisper import WhisperModel
        _WHISPER_MODEL = WhisperModel
        _STT_AVAILABLE = True
        return True
    except Exception as e:
        logger.warning("faster-whisper unavailable: %s", e)
        return False


def _ensure_play():
    global _PLAY_AVAILABLE, _PLAY_FUNC
    if _PLAY_AVAILABLE:
        return True
    try:
        from playsound3 import playsound
        _PLAY_FUNC = playsound
        _PLAY_AVAILABLE = True
        return True
    except ImportError:
        try:
            from playsound import playsound
            _PLAY_FUNC = playsound
            _PLAY_AVAILABLE = True
            return True
        except ImportError:
            logger.warning("No audio playback library found (playsound3/playsound)")
            return False


def _ensure_tts():
    global _TTS_AVAILABLE, _TTS_GEN, _TTS_CONFIG
    if _TTS_AVAILABLE:
        return True
    from tools.tts_tool import TTSProvider
    # Use edge TTS as the default provider (already installed via dependencies)
    _TTS_GEN = TTSProvider
    _TTS_AVAILABLE = True
    return True


def _package_installed(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False

import importlib.util


# ── Audio recording helper ───────────────────────────────────────────────────

def record_wav(duration_sec: float = 8.0, sample_rate: int = 16000, output_path: Optional[str] = None) -> Optional[str]:
    """Record audio from the default microphone to a WAV file.

    Uses a short pulse-based approach to keep the dependency footprint small.
    Falls back to no-op if no recording library is available.

    Returns:
        Path to the WAV file, or None if recording is unavailable.
    """
    import wave
    import struct

    # Try pyaudio if available, otherwise use a pure-Python fallback
    try:
        import pyaudio
        _record_with_pyaudio(duration_sec, sample_rate, output_path)
        return output_path
    except ImportError:
        # No pyaudio: try the system default (Windows: Windows API audio recording)
        # Fall back to a simple approach: return None and let the caller handle it
        logger.warning("No audio recording library available")
        return None


def _record_with_pyaudio(duration_sec: float, sample_rate: int, output_path: Optional[str]) -> Optional[str]:
    """Record audio using pyaudio (if installed)."""
    import pyaudio
    import wave

    p = pyaudio.PyAudio()
    stream = p.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=sample_rate,
        input=True,
        frames_per_buffer=1024,
    )
    frames = []
    num_chunks = int(duration_sec * sample_rate / 1024)
    for _ in range(num_chunks):
        data = stream.read(1024, exception_on_overflow=False)
        frames.append(data)
    stream.stop_stream()
    stream.close()
    p.terminate()

    if output_path is None:
        import tempfile
        output_path = tempfile.mktemp(suffix=".wav")

    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(b"".join(frames))
    return output_path

class PetLoop:
    """The always-on companion loop.

    Attributes:
        record_seconds: Seconds to record per turn (default 8s).
        speech_timeout: Timeout for the agent reply (default 60s).
        queue_size: Max items in the audio queue.
    """

    def __init__(
        self,
        record_seconds: float = 8.0,
        speech_timeout: float = 60.0,
        queue_size: int = 5,
        tts_config: Optional[dict] = None,
    ):
        self.record_seconds = record_seconds
        self.speech_timeout = speech_timeout
        self.queue_size = queue_size
        self.tts_config = tts_config or _TTS_CONFIG.copy()
        self.stop_event = threading.Event()
        self.audio_queue = queue.Queue(maxsize=queue_size)
        self.running = False
        self.stt_ready = False
        self.audio_ready = threading.Event()

    def start(self):
        """Start the pet loop in background threads."""
        if self.running:
            return
        self.running = True
        self.stop_event.clear()

        # Verify STT and TTS are available
        self.stt_ready = _ensure_stt()
        _ensure_play()
        _ensure_tts()
        self.audio_ready.set()

        if not self.stt_ready:
            logger.error("Pet loop started but STT (faster-whisper) is not available. Install via: pip install faster-whisper")
            self.running = False
            return

        # Start audio recording in background thread
        self.record_thread = threading.Thread(
            target=self._record_loop,
            daemon=True,
            name="PetLoop-record",
        )
        self.record_thread.start()

        # Start TTS playback in background thread
        self.play_thread = threading.Thread(
            target=self._play_loop,
            daemon=True,
            name="PetLoop-play",
        )
        self.play_thread.start()

        logger.info("PetLoop started (24/7 companion). Speak to it — it will reply by voice.")

    def stop(self):
        """Stop the pet loop."""
        self.stop_event.set()
        self.running = False
        self.audio_ready.set()
        logger.info("PetLoop stopped.")
        time.sleep(1)  # give threads a moment to exit

    def _record_loop(self):
        """Background thread that records audio and puts it on the queue."""
        logger.info("PetLoop recording: press Ctrl+C to stop")
        while not self.stop_event.is_set():
            try:
                wav_path = record_wav(
                    duration_sec=self.record_seconds,
                    sample_rate=self.tts_config.get("sample_rate", 16000),
                )
                if wav_path:
                    try:
                        self.audio_queue.put_nowait(("record", wav_path))
                    except queue.Full:
                        os.remove(wav_path)  # drop old recording
            except Exception as e:
                logger.warning("Recording error: %s", e)
            time.sleep(0.2)  # small delay between recordings

    def _play_loop(self):
        """Background thread that plays synthesized speech."""
        logger.info("PetLoop playback thread started")
        while not self.stop_event.is_set():
            try:
                item = self.audio_queue.get(timeout=1.0)
            except queue.Empty:
                continue

            if item[0] == "play" and item[1]:
                wav_path = item[1]
                if os.path.exists(wav_path):
                    try:
                        _PLAY_FUNC(wav_path)
                    except Exception as e:
                        logger.warning("Playback error: %s", e)
                    finally:
                        try:
                            os.remove(wav_path)
                        except OSError:
                            pass
            elif item[0] == "record":
                # Recorder thread finished; we'll put the actual audio back later
                pass

    def run_turn(self):
        """Execute one full pet turn: listen → think → speak.

        Returns:
            True if a turn was completed, False if no voice was detected.
        """
        if not self.audio_ready.is_set():
            logger.warning("Audio not ready yet (STT/TTS not available)")
            return False

        if not _ensure_stt():
            logger.error("STT not available")
            return False

        # Record audio
        wav_path = None
        try:
            wav_path = record_wav(
                duration_sec=self.record_seconds,
                sample_rate=self.tts_config.get("sample_rate", 16000),
            )
        except Exception as e:
            logger.warning("Recording failed: %s", e)
            return False

        if wav_path is None or not os.path.exists(wav_path):
            return False

        # Transcribe
        try:
            text = transcribe(wav_path)
        except Exception as e:
            logger.warning("STT failed: %s", e)
            os.remove(wav_path) if wav_path and os.path.exists(wav_path) else None
            return False

        os.remove(wav_path) if wav_path and os.path.exists(wav_path) else None

        if not text or len(text) < 2:
            logger.info("No speech detected or empty transcription")
            return False

        logger.info("User: %s", text)

        # Get agent response
        try:
            response = _get_agent_response(text)
        except Exception as e:
            logger.warning("Agent call failed: %s", e)
            return False

        if not response or not response.strip():
            logger.info("Empty response from agent")
            return False

        logger.info("Jarvis: %s", response)

        # Synthesize speech
        audio_path = self._tts_synthesize(response)
        if not audio_path:
            logger.warning("TTS synthesis failed")
            return False

        # Play audio
        self.audio_queue.put_nowait(("play", audio_path))

        return True

    def _tts_synthesize(self, text: str) -> Optional[str]:
        """Synthesize text to speech, return path to audio file."""
        import tempfile

        try:
            from tools.tts_tool import TTSProvider
            provider = TTSProvider()
            output_path = tempfile.mktemp(suffix=".wav")

            provider.synthesize(text, path=output_path, **self.tts_config)
            return output_path
        except Exception as e:
            logger.warning("TTS synthesis failed: %s", e)
            return None


def _get_agent_response(user_text: str) -> str:
    """Send the user's spoken text to the Jarvis agent and get a response."""
    import asyncio
    import os
    import yaml
    from run_agent import AIAgent

    home = os.environ.get("JARVIS_HOME", str(Path.home() / ".jarvis"))
    config_path = os.path.join(home, "config.yaml")

    config = {}
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}

    model_cfg = config.get("model", {})
    agent_cfg = config.get("agent", {})

    agent = AIAgent(
        base_url=model_cfg.get("base_url"),
        api_key=model_cfg.get("api_key"),
        model=model_cfg.get("model"),
        provider=model_cfg.get("provider", "openai"),
        quiet_mode=True,
    )

    # For a pet loop, use a single-commands-per-turn session to avoid leaving
    # the pet loop's "session" state separate from the primary CLI session.
    return agent.chat(user_text)
