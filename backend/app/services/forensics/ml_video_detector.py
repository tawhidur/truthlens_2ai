"""
Real machine-learning video deepfake / AI detection.

Samples frames from a video with OpenCV and runs two ML signals on each frame:

  * the image AI-detection ensemble (``ml_detector``) — was the frame
    AI-generated / synthetic?
  * a ViT deepfake classifier (``Wvolf/ViT_Deepfake_Detection``) — does the
    frame show face-swap / deepfake manipulation?

Per-frame scores are aggregated (mean + max) to produce video-level AI and
deepfake probabilities. Fully transparent: the number of frames sampled and the
per-model averages are returned for reporting.

Returns ``None`` if OpenCV / the ML stack is unavailable so the caller falls
back to heuristics.
"""

from __future__ import annotations

import logging
import threading
from typing import Optional

from app.services.forensics.ml_detector import detect_ai_image_pil

logger = logging.getLogger("truthlens.ml.video")

_DEEPFAKE_MODEL = "Wvolf/ViT_Deepfake_Detection"
_MAX_FRAMES = 8

_pipeline = None
_load_done = False
_load_lock = threading.Lock()


def _get_deepfake_pipeline():
    global _pipeline, _load_done
    if _pipeline is not None:
        return _pipeline
    with _load_lock:
        if _pipeline is not None or _load_done:
            return _pipeline
        try:
            from app.core.config import settings

            if not settings.enable_ml:
                logger.info("ML disabled (enable_ml=False); video uses heuristics only.")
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

            logger.info("Loading video deepfake model '%s' (device=%s)...", _DEEPFAKE_MODEL, device)
            _pipeline = pipeline("image-classification", model=_DEEPFAKE_MODEL, device=device)
            logger.info("Video deepfake model loaded.")
        except Exception as exc:
            logger.warning("Video deepfake model unavailable (%s).", exc)
            _pipeline = None
        finally:
            _load_done = True
    return _pipeline


def is_available() -> bool:
    return _get_deepfake_pipeline() is not None


def _frame_deepfake_prob(pipe, pil_image) -> Optional[float]:
    try:
        preds = pipe(pil_image)
        fake = real = None
        for p in preds:
            label, score = p["label"].lower(), float(p["score"])
            if "fake" in label or "deepfake" in label:
                fake = max(fake or 0.0, score)
            elif "real" in label:
                real = max(real or 0.0, score)
        if fake is not None:
            return fake * 100.0
        if real is not None:
            return (1.0 - real) * 100.0
    except Exception:
        pass
    return None


def _sample_frames_cv2(file_path: str, max_frames: int):
    import cv2
    from PIL import Image

    out = []
    cap = cv2.VideoCapture(file_path)
    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
        step = max(1, total // max_frames) if total > 0 else 1
        idx = 0
        while len(out) < max_frames:
            if total > 0:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok:
                break
            out.append(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
            idx += step
            if total <= 0 and len(out) >= max_frames:
                break
    finally:
        cap.release()
    return out


def _sample_frames_imageio(file_path: str, max_frames: int):
    """Fallback for codecs OpenCV can't decode, using imageio's static ffmpeg."""
    import imageio
    from PIL import Image

    out = []
    reader = imageio.get_reader(file_path, "ffmpeg")
    try:
        meta = reader.get_meta_data()
        nframes = meta.get("nframes")
        if not isinstance(nframes, int) or nframes <= 0 or nframes == float("inf"):
            fps = meta.get("fps") or 0
            dur = meta.get("duration") or 0
            nframes = int(fps * dur) if fps and dur else 0
        if nframes > 0:
            step = max(1, nframes // max_frames)
            for idx in range(0, nframes, step):
                if len(out) >= max_frames:
                    break
                try:
                    out.append(Image.fromarray(reader.get_data(idx)))
                except Exception:
                    break
        else:
            for i, frame in enumerate(reader):
                if i % 10 == 0:
                    out.append(Image.fromarray(frame))
                if len(out) >= max_frames:
                    break
    finally:
        reader.close()
    return out


def _sample_frames(file_path: str, max_frames: int = _MAX_FRAMES):
    """Return up to ``max_frames`` evenly-spaced frames as PIL RGB images.

    OpenCV handles the common codecs; imageio (bundled ffmpeg) is the fallback
    for anything OpenCV can't decode.
    """
    try:
        frames = _sample_frames_cv2(file_path, max_frames)
        if frames:
            return frames
    except Exception as exc:
        logger.warning("OpenCV frame sampling failed (%s); trying imageio.", exc)
    try:
        return _sample_frames_imageio(file_path, max_frames)
    except Exception as exc:
        logger.warning("imageio frame sampling failed: %s", exc)
        return []


def detect_ai_video(file_path: str) -> Optional[dict]:
    """
    Returns::

        {
            "ai_probability": float,        # 0-100, mean frame AI score
            "deepfake_probability": float,  # 0-100, blended mean/max frame deepfake score
            "frames_analyzed": int,
            "deepfake_model": str,
            "ai_model": str,
        }

    or ``None`` if no frame could be analysed.
    """
    df_pipe = _get_deepfake_pipeline()
    ai_available = True

    ai_scores: list[float] = []
    df_scores: list[float] = []
    frames = 0

    try:
        for pil in _sample_frames(file_path):
            frames += 1
            if ai_available:
                ai_res = detect_ai_image_pil(pil)
                if ai_res is not None:
                    ai_scores.append(ai_res["ai_probability"])
                else:
                    ai_available = False
            if df_pipe is not None:
                dfp = _frame_deepfake_prob(df_pipe, pil)
                if dfp is not None:
                    df_scores.append(dfp)
    except Exception as exc:
        logger.warning("Video frame sampling failed for %s: %s", file_path, exc)

    if frames == 0 or (not ai_scores and not df_scores):
        return None

    ai_prob = round(sum(ai_scores) / len(ai_scores), 1) if ai_scores else 0.0
    # Deepfake: blend mean with max so a few strongly-fake frames are not
    # washed out by many clean frames.
    if df_scores:
        df_mean = sum(df_scores) / len(df_scores)
        df_max = max(df_scores)
        df_prob = round(0.6 * df_mean + 0.4 * df_max, 1)
    else:
        df_prob = 0.0

    return {
        "ai_probability": ai_prob,
        "deepfake_probability": df_prob,
        "frames_analyzed": frames,
        "deepfake_model": _DEEPFAKE_MODEL if df_scores else "",
        "ai_model": "image ensemble" if ai_scores else "",
    }
