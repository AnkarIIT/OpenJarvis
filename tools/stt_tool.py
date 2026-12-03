#!/usr/bin/env python3
"""Speech-to-text tool: offline voice-to-text using faster-whisper.

Used by the ``/pet`` always-on companion loop so the user can speak to Jarvis
and Jarvis replies by voice. Backends: faster-whisper (on-device, offline) via
the ``stt.faster_whisper`` lazy dependency; the Voice Keypad is not a replacement
for faster-whisper — it is a different input channel and is not wired through
this tool.

Single-shot usage:
    from tools.stt_tool import _transcribe
    text = _transcribe(audio_path)
    print(text)

Continuous capture is handled by :mod:`tools.pet_loop` (the PetLoop class) which
records audio in a background thread, writes a WAV, and calls this module.
"""

import logging
import os
import io
import subprocess

logger = logging.getLogger(__name__)

# ── lazy imports (do not import faster_whisper at module top) ─────────────────

_import_faster_whisper = None

def _ensure_faster_whisper():
    global _import_faster_whisper
    if _import_faster_whisper is not None:
        return _import_faster_whisper
    try:
        # This import triggers the faster-whisper install via lazy_deps ensure()
        import faster_whisper  # noqa: F401
        _import_faster_whisper = faster_whisper
        return faster_whisper
    except ImportError:
        from tools.lazy_deps import ensure
        ensure("stt.faster_whisper", prompt=False)
        import faster_whisper  # noqa: F401
        _import_faster_whisper = faster_whisper
        return faster_whisper

def _available():
    try:
        _ensure_faster_whisper()
        return True
    except Exception:
        return False

# ── main transcription ────────────────────────────────────────────────────────

def transcribe(audio_path: str, language: str = "en") -> str:
    """Transcribe an audio file to text using faster-whisper.

    Args:
        audio_path: Path to a WAV file (16-bit PCM, 16kHz mono recommended).
        language: BCP-47 language code (default "en"). Use "auto" for auto-detection.

    Returns:
        Transcribed text.
    """
    faster_whisper = _ensure_faster_whisper()
    from faster_whisper import WhisperModel

    # Small, fast model for a pet assistant
    model_size = os.environ.get("PET_STT_MODEL", "base")
    logger.info("Loading STT model: %s (language=%s)", model_size, language)

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio_path,
        language=language if language != "auto" else None,
        beam_size=5,
        vad_filter=True,
        vad_parameters={"threshold": 0.5, "min_speech_duration_ms": 200, "max_speech_duration_s": 30},
    )

    text_parts = []
    for segment in segments:
        text_parts.append(segment.text.strip())

    full_text = " ".join(text_parts).strip()
    logger.info("STT result (lang=%s, prob=%.2f): %s", info.language, info.language_probability, full_text)
    return full_text

def transcribe_stream(audio_fp, language: str = "en") -> str:
    """Transcribe from an open file-like object (used by pet loop for pipe recording).

    Args:
        audio_fp: Open binary file handle (WAV data).
        language: BCP-47 language code.
    Returns:
        Transcribed text.
    """
    faster_whisper = _ensure_faster_whisper()
    from faster_whisper import WhisperModel

    model_size = os.environ.get("PET_STT_MODEL", "base")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    # Rewind file handle if possible
    try:
        audio_fp.seek(0)
    except (AttributeError, io.UnsupportedOperation):
        pass

    segments, info = model.transcribe(
        audio_fp,
        language=language if language != "auto" else None,
        beam_size=5,
        vad_filter=True,
        vad_parameters={"threshold": 0.5, "min_speech_duration_ms": 200, "max_speech_duration_s": 30},
    )

    text_parts = []
    for segment in segments:
        text_parts.append(segment.text.strip())

    return " ".join(text_parts).strip()
