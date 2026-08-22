from __future__ import annotations

import os
import struct

from app.models.schemas import EvidenceItem, EvidenceSeverity, MetadataFinding
from app.services.forensics.ml_video_detector import detect_ai_video


def _read_mp4_metadata(file_path: str) -> dict:
    """
    Parse top-level ISO Base Media File Format (MP4/MOV) boxes to extract
    basic metadata without any external dependency. Returns a dict with
    whatever was found (duration_s, width, height, creation_time).
    """
    result: dict = {}
    try:
        with open(file_path, "rb") as f:
            data = f.read(min(os.path.getsize(file_path), 4 * 1024 * 1024))

        offset = 0
        while offset + 8 <= len(data):
            box_size = struct.unpack_from(">I", data, offset)[0]
            box_type = data[offset + 4 : offset + 8]
            if box_size < 8:
                break
            if box_type == b"moov":
                _parse_moov(data, offset + 8, offset + box_size, result)
            offset += box_size
    except Exception:
        pass
    return result


def _parse_moov(data: bytes, start: int, end: int, result: dict) -> None:
    offset = start
    while offset + 8 <= end:
        box_size = struct.unpack_from(">I", data, offset)[0]
        box_type = data[offset + 4 : offset + 8]
        if box_size < 8:
            break
        if box_type == b"mvhd" and offset + 32 <= end:
            # Movie Header Box — version 0: 4+4+4+4+4+4+36+4+4+4+4 bytes
            ver = data[offset + 8]
            if ver == 0 and offset + 32 <= end:
                time_scale = struct.unpack_from(">I", data, offset + 20)[0]
                duration = struct.unpack_from(">I", data, offset + 24)[0]
                if time_scale:
                    result["duration_s"] = duration / time_scale
        if box_type == b"trak":
            _parse_trak(data, offset + 8, offset + box_size, result)
        offset += box_size


def _parse_trak(data: bytes, start: int, end: int, result: dict) -> None:
    offset = start
    while offset + 8 <= end:
        box_size = struct.unpack_from(">I", data, offset)[0]
        box_type = data[offset + 4 : offset + 8]
        if box_size < 8:
            break
        if box_type == b"tkhd" and offset + 84 <= end:
            ver = data[offset + 8]
            if ver == 0 and offset + 84 <= end:
                w_fp = struct.unpack_from(">I", data, offset + 76)[0]
                h_fp = struct.unpack_from(">I", data, offset + 80)[0]
                w = w_fp >> 16
                h = h_fp >> 16
                if w > 0 and h > 0:
                    result.setdefault("width", w)
                    result.setdefault("height", h)
        if box_type in (b"mdia", b"minf", b"stbl"):
            _parse_trak(data, offset + 8, offset + box_size, result)
        offset += box_size


def analyze_video(file_path: str) -> dict:
    evidence: list[EvidenceItem] = []
    metadata: list[MetadataFinding] = []
    signals = {"ai_score": 0.0, "manip_score": 0.0, "deepfake_score": 0.0}

    file_size = os.path.getsize(file_path)
    ext = os.path.splitext(file_path)[1].lower()
    container = ext.lstrip(".").upper()

    metadata.append(MetadataFinding(key="File Size", value=f"{file_size / 1_048_576:.2f} MB", status="normal"))
    metadata.append(MetadataFinding(key="Container", value=container, status="normal"))

    # ── Parse MP4/MOV container headers ──────────────────────────────────────
    mp4_meta: dict = {}
    if ext in (".mp4", ".mov", ".m4v"):
        mp4_meta = _read_mp4_metadata(file_path)

    duration_s: float | None = mp4_meta.get("duration_s")
    vid_width: int | None = mp4_meta.get("width")
    vid_height: int | None = mp4_meta.get("height")

    if duration_s is not None:
        metadata.append(MetadataFinding(key="Duration", value=f"{duration_s:.1f}s", status="normal"))
    if vid_width and vid_height:
        metadata.append(MetadataFinding(key="Dimensions", value=f"{vid_width}×{vid_height}", status="normal"))

    # ── Bitrate estimation ────────────────────────────────────────────────────
    if duration_s and duration_s > 0:
        bitrate_kbps = (file_size * 8) / (duration_s * 1000)
        metadata.append(MetadataFinding(
            key="Estimated Bitrate",
            value=f"{bitrate_kbps:.0f} kbps",
            status="suspicious" if bitrate_kbps < 200 else "normal",
        ))
        if bitrate_kbps < 150:
            signals["manip_score"] += 20
            evidence.append(
                EvidenceItem(
                    id="vid-low-bitrate",
                    title="Very low video bitrate",
                    description=(
                        f"Estimated bitrate of {bitrate_kbps:.0f} kbps is well below typical "
                        "video quality. Heavy compression can indicate re-encoding after manipulation "
                        "or AI generation pipelines that export at low quality."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Video Forensics",
                )
            )
        elif bitrate_kbps < 400:
            signals["manip_score"] += 8
            evidence.append(
                EvidenceItem(
                    id="vid-moderate-compression",
                    title="Below-average video bitrate",
                    description=(
                        f"Estimated bitrate of {bitrate_kbps:.0f} kbps is lower than typical "
                        "unedited video, suggesting possible aggressive compression or re-encoding."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="Video Forensics",
                )
            )
    else:
        # No duration info — fall back to raw file-size heuristic
        mb = file_size / 1_048_576
        metadata.append(MetadataFinding(
            key="Bitrate Estimate",
            value="Unknown — duration not parseable" if ext in (".mp4", ".mov") else "Unsupported container",
            status="normal",
        ))
        if mb < 0.5:
            signals["manip_score"] += 15
            evidence.append(
                EvidenceItem(
                    id="vid-tiny-file",
                    title="Unusually small video file",
                    description=(
                        f"File size of {mb:.2f} MB is extremely small for a video. This may indicate "
                        "very short duration, extreme compression, or a corrupt/synthetic file."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Video Forensics",
                )
            )

    # ── Deepfake-associated dimensions (common AI video outputs) ─────────────
    deepfake_dims = {(256, 256), (512, 512), (256, 384), (384, 256)}
    if vid_width and vid_height and (vid_width, vid_height) in deepfake_dims:
        signals["deepfake_score"] += 20
        signals["ai_score"] += 15
        evidence.append(
            EvidenceItem(
                id="vid-deepfake-dims",
                title="Dimensions match deepfake generation sizes",
                description=(
                    f"Video resolution of {vid_width}×{vid_height} matches common face-swap "
                    "and deepfake model output sizes."
                ),
                severity=EvidenceSeverity.WARNING,
                category="Deepfake Detection",
            )
        )

    # ── Very short clip (common for deepfake demos) ───────────────────────────
    if duration_s is not None and 0 < duration_s < 5:
        signals["ai_score"] += 8
        evidence.append(
            EvidenceItem(
                id="vid-short-clip",
                title="Very short video clip",
                description=(
                    f"Duration of {duration_s:.1f}s is very brief. Deepfake and AI-generated "
                    "video samples are often short demonstration clips."
                ),
                severity=EvidenceSeverity.INFO,
                category="Deepfake Detection",
            )
        )

    # ── Propagate manipulation to deepfake score ─────────────────────────────
    signals["deepfake_score"] += min(20, signals["manip_score"] * 0.6)
    signals["ai_score"] += min(15, signals["manip_score"] * 0.4)

    # ── ML frame-level detection (authoritative AI + deepfake signal) ─────────
    ml_models: list[dict] = []
    ml_result = detect_ai_video(file_path)

    # Audio-only container (e.g. an MP4 with no video stream): route to the
    # voice-clone detector so we still produce a real ML verdict.
    if ml_result is None:
        from app.services.forensics.ml_audio_detector import detect_ai_audio

        audio_res = detect_ai_audio(file_path)
        if audio_res is not None:
            ap = audio_res["ai_probability"]
            signals["ai_score"] = max(signals["ai_score"], ap)
            ml_models.append(
                {"name": audio_res["model"], "architecture": "wav2vec2", "aiProbability": ap, "label": "audio-track"}
            )
            metadata.append(
                MetadataFinding(key="Audio Track (no video stream)", value=f"{ap:.1f}% synthetic", status="suspicious" if ap >= 50 else "normal")
            )
            evidence.insert(
                0,
                EvidenceItem(
                    id="vid-audio-only",
                    title=f"Audio-only file: {('synthetic' if ap >= 50 else 'authentic')} voice ({ap:.0f}% synthetic)",
                    description=(
                        "This container has no video stream — only an audio track. A wav2vec2 "
                        f"voice-clone classifier analysed the audio: {ap:.0f}% synthetic."
                    ),
                    severity=EvidenceSeverity.HIGH if ap >= 60 else EvidenceSeverity.INFO,
                    category="Voice Cloning",
                ),
            )

    if ml_result is not None:
        ml_ai = ml_result["ai_probability"]
        ml_df = ml_result["deepfake_probability"]
        frames = ml_result["frames_analyzed"]

        metadata.append(MetadataFinding(key="Frames Analyzed (ML)", value=str(frames), status="normal"))
        metadata.append(
            MetadataFinding(
                key="ML Frame AI Score",
                value=f"{ml_ai:.1f}% AI",
                status="suspicious" if ml_ai >= 50 else "normal",
            )
        )
        metadata.append(
            MetadataFinding(
                key="ML Deepfake Score",
                value=f"{ml_df:.1f}% deepfake",
                status="suspicious" if ml_df >= 50 else "normal",
            )
        )
        if ml_result.get("ai_model"):
            ml_models.append({"name": "Image ensemble (sampled frames)", "architecture": "SwinV2 ×2", "aiProbability": ml_ai, "label": ""})
        if ml_result.get("deepfake_model"):
            ml_models.append({"name": ml_result["deepfake_model"], "architecture": "ViT", "aiProbability": ml_df, "label": "deepfake"})

        # ML is authoritative — it sets the AI and deepfake scores directly,
        # while heuristic compression findings remain as manipulation signal.
        if ml_result.get("ai_model"):
            signals["ai_score"] = ml_ai
        signals["deepfake_score"] = max(signals["deepfake_score"], ml_df)

        if ml_df >= 50 or ml_ai >= 60:
            severity = EvidenceSeverity.CRITICAL if max(ml_df, ml_ai) >= 80 else EvidenceSeverity.HIGH
            evidence.insert(
                0,
                EvidenceItem(
                    id="vid-ml-detection",
                    title=f"Frame ML analysis: {ml_df:.0f}% deepfake / {ml_ai:.0f}% AI",
                    description=(
                        f"Across {frames} sampled frames, a ViT deepfake classifier and the image "
                        f"AI ensemble flagged synthetic/manipulated content (deepfake {ml_df:.0f}%, "
                        f"AI {ml_ai:.0f}%). This is the primary model-based signal."
                    ),
                    severity=severity,
                    category="Deepfake Detection",
                ),
            )
        elif ml_df <= 35 and ml_ai <= 40:
            evidence.insert(
                0,
                EvidenceItem(
                    id="vid-ml-detection",
                    title=f"Frame ML analysis: likely authentic",
                    description=(
                        f"Across {frames} sampled frames, deepfake and AI detectors found no strong "
                        f"manipulation (deepfake {ml_df:.0f}%, AI {ml_ai:.0f}%). Content appears authentic."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="Deepfake Detection",
                ),
            )
        else:
            evidence.insert(
                0,
                EvidenceItem(
                    id="vid-ml-detection",
                    title=f"Frame ML analysis: inconclusive (deepfake {ml_df:.0f}%, AI {ml_ai:.0f}%)",
                    description=(
                        f"Across {frames} sampled frames the detectors returned borderline scores. "
                        "Low resolution or heavy compression can reduce certainty."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Deepfake Detection",
                ),
            )

    if not evidence:
        evidence.append(
            EvidenceItem(
                id="vid-basic",
                title="No significant video anomalies detected",
                description=(
                    "Container-level inspection found no strong manipulation or deepfake indicators. "
                    "Frame-level deepfake detection (facial landmark analysis, blending boundary "
                    "detection) requires an OpenCV/PyTorch pipeline and would run in production."
                ),
                severity=EvidenceSeverity.INFO,
                category="Video Forensics",
            )
        )

    signals["ai_score"] = min(95, signals["ai_score"])
    signals["manip_score"] = min(85, signals["manip_score"])
    signals["deepfake_score"] = min(95, signals["deepfake_score"])

    return {"evidence": evidence, "metadata": metadata, "signals": signals, "ml_models": ml_models}
