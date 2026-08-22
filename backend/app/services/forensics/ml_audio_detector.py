"""
Real machine-learning audio deepfake / voice-clone detection.

Uses a wav2vec2-based classifier (``MelodyMachine/Deepfake-audio-detection-V2``)
to produce a genuine probability that a clip is synthetic (TTS / voice-cloned /
spoofed). This is the *authoritative* signal for audio; the WAV-header
heuristics are retained only as supporting evidence.

Audio is decoded with librosa (resampled to 16 kHz mono) so MP3/FLAC/AAC/OGG
all work, not just WAV. Loads lazily and caches the pipeline process-wide.
Returns ``None`` if the ML stack or model is unavailable so the caller falls
back to heuristics.
"""

from __future__ import annotations

import logging
import threading
from typing import Optional

logger = logging.getLogger("truthlens.ml.audio")

_MODEL_NAME = "MelodyMachine/Deepfake-audio-detection-V2"
_TARGET_SR = 16000

_AI_TOKENS = ("fake", "spoof", "synthetic", "clone", "generated", "ai", "deepfake")
_REAL_TOKENS = ("real", "bonafide", "bona-fide", "genuine", "human", "authentic")

_pipeline = None
_load_done = False
_load_lock = threading.Lock()


def _get_pipeline():
    global _pipeline, _load_done
    if _pipeline is not None:
        return _pipeline
    with _load_lock:
        if _pipeline is not None or _load_done:
            return _pipeline
        try:
            from app.core.config import settings

            if not settings.enable_ml:
                logger.info("ML disabled (enable_ml=False); audio uses heuristics only.")
                _pipeline = None
                return _pipeline

            import torch  # noqa: F401
            from transformers import pipeline

            device = -1
            try:
                if torch.backends.mps.is_available():
                    device = "mps"
                elif torch.cuda.is_available():
                    device = 0
            except Exception:
                device = -1

            logger.info("Loading audio deepfake model '%s' (device=%s)...", _MODEL_NAME, device)
            _pipeline = pipeline("audio-classification", model=_MODEL_NAME, device=device)
            logger.info("Audio deepfake model loaded.")
        except Exception as exc:
            logger.warning("Audio ML detector unavailable (%s). Falling back to heuristics.", exc)
            _pipeline = None
        finally:
            _load_done = True
    return _pipeline


def is_available() -> bool:
    return _get_pipeline() is not None


def _load_audio(file_path: str):
    """Load audio as 16 kHz mono float32, robust across formats.

    Tries librosa first; if that fails (e.g. AAC/MP3 without a system codec),
    transcodes via the bundled imageio-ffmpeg binary into a temp WAV.
    """
    import numpy as np

    try:
        import librosa

        audio, _ = librosa.load(file_path, sr=_TARGET_SR, mono=True)
        if audio is not None and len(audio) > 0:
            return audio
    except Exception as exc:
        logger.info("librosa load failed (%s); trying ffmpeg transcode.", exc)

    # ffmpeg fallback
    try:
        import subprocess
        import tempfile

        import imageio_ffmpeg
        import soundfile as sf

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        subprocess.run(
            [ffmpeg, "-y", "-i", file_path, "-ac", "1", "-ar", str(_TARGET_SR), tmp_path],
            check=True,
            capture_output=True,
        )
        audio, _ = sf.read(tmp_path, dtype="float32")
        import os

        os.unlink(tmp_path)
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        return np.asarray(audio, dtype="float32")
    except Exception as exc:
        logger.warning("ffmpeg audio transcode failed for %s: %s", file_path, exc)
        return None


def detect_ai_audio(file_path: str) -> Optional[dict]:
    """
    Returns ``{"ai_probability": float, "label": str, "model": str}`` where
    ``ai_probability`` (0-100) is the model's confidence the audio is synthetic,
    or ``None`` if unavailable / inference fails.
    """
    pipe = _get_pipeline()
    if pipe is None:
        return None

    try:
        audio = _load_audio(file_path)
        if audio is None or len(audio) == 0:
            return None

        # Cap to first 30s to bound inference cost
        max_len = _TARGET_SR * 30
        if len(audio) > max_len:
            audio = audio[:max_len]

        preds = pipe({"array": audio, "sampling_rate": _TARGET_SR})

        ai_score = None
        real_score = None
        top = preds[0]["label"] if preds else "unknown"
        for p in preds:
            label, score = p["label"].lower(), float(p["score"])
            if any(t in label for t in _REAL_TOKENS):
                real_score = max(real_score or 0.0, score)
            elif any(t in label for t in _AI_TOKENS):
                ai_score = max(ai_score or 0.0, score)

        if ai_score is not None:
            ai_prob = ai_score * 100.0
        elif real_score is not None:
            ai_prob = (1.0 - real_score) * 100.0
        else:
            return None

        return {
            "ai_probability": round(ai_prob, 1),
            "label": top,
            "model": _MODEL_NAME,
        }
    except Exception as exc:
        logger.warning("Audio ML inference failed for %s: %s", file_path, exc)
        return None
