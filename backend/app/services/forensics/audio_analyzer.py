from __future__ import annotations

import os
import struct
import wave

from app.models.schemas import EvidenceItem, EvidenceSeverity, MetadataFinding
from app.services.forensics.ml_audio_detector import detect_ai_audio

# Heuristic audio AI-evidence that is speculative on its own; suppressed when
# the ML model is confident the clip is authentic.
_SPECULATIVE_AUDIO_EVIDENCE = {
    "audio-tts-sample-rate",
    "audio-mono-tts",
    "audio-short",
    "audio-low-amplitude",
    "audio-low-dynamic",
    "audio-small-compressed",
}

# Sample rates commonly used by TTS / voice-cloning models
_TTS_SAMPLE_RATES = {8000, 11025, 16000, 22050, 24000}
# Sample rates typical of professional recording or high-quality TTS
_HIFI_RATES = {44100, 48000, 88200, 96000}


def analyze_audio(file_path: str) -> dict:
    evidence: list[EvidenceItem] = []
    metadata: list[MetadataFinding] = []
    signals = {"ai_score": 0.0, "manip_score": 0.0, "deepfake_score": 0.0}

    file_size = os.path.getsize(file_path)
    ext = os.path.splitext(file_path)[1].lower()

    metadata.append(MetadataFinding(key="File Size", value=f"{file_size:,} bytes", status="normal"))
    metadata.append(MetadataFinding(key="Format", value=ext.lstrip(".").upper() or "Unknown", status="normal"))

    if ext == ".wav":
        try:
            with wave.open(file_path, "rb") as wf:
                n_channels = wf.getnchannels()
                sample_rate = wf.getframerate()
                n_frames = wf.getnframes()
                sample_width = wf.getsampwidth()  # bytes per sample
                duration = n_frames / sample_rate if sample_rate else 0
                bit_depth = sample_width * 8

                metadata.append(MetadataFinding(key="Sample Rate", value=f"{sample_rate} Hz", status="normal"))
                metadata.append(MetadataFinding(key="Channels", value=str(n_channels), status="normal"))
                metadata.append(MetadataFinding(
                    key="Duration",
                    value=f"{duration:.1f}s",
                    status="normal",
                ))
                metadata.append(MetadataFinding(
                    key="Bit Depth",
                    value=f"{bit_depth}-bit",
                    status="normal",
                ))

                # ── TTS-typical sample rate ───────────────────────────────
                if sample_rate in _TTS_SAMPLE_RATES:
                    signals["ai_score"] += 18
                    evidence.append(
                        EvidenceItem(
                            id="audio-tts-sample-rate",
                            title="TTS-associated sample rate",
                            description=(
                                f"Sample rate of {sample_rate} Hz is commonly used by "
                                "text-to-speech and voice-cloning systems (e.g. 16 kHz, 22.05 kHz). "
                                "Authentic microphone recordings typically use 44.1 kHz or 48 kHz."
                            ),
                            severity=EvidenceSeverity.WARNING,
                            category="Audio Forensics",
                        )
                    )

                # ── Mono channel (typical of synthetic speech) ────────────
                if n_channels == 1 and sample_rate in _TTS_SAMPLE_RATES:
                    signals["ai_score"] += 8
                    evidence.append(
                        EvidenceItem(
                            id="audio-mono-tts",
                            title="Mono channel at low sample rate",
                            description=(
                                "Mono audio at a low sample rate is a strong signature of "
                                "TTS or voice-cloning pipelines, which generate single-channel "
                                "speech rather than full stereo captures."
                            ),
                            severity=EvidenceSeverity.WARNING,
                            category="Audio Forensics",
                        )
                    )

                # ── Very short duration ───────────────────────────────────
                if 0 < duration < 2.0:
                    signals["ai_score"] += 8
                    evidence.append(
                        EvidenceItem(
                            id="audio-short",
                            title="Unusually short audio clip",
                            description=(
                                f"Duration of {duration:.1f}s is very brief. Synthetic speech "
                                "samples and voice-cloning demos are often short clips."
                            ),
                            severity=EvidenceSeverity.INFO,
                            category="Audio Forensics",
                        )
                    )

                # ── Dynamic range analysis ────────────────────────────────
                frames = wf.readframes(min(n_frames, sample_rate * 3))
                if frames and sample_width == 2:
                    samples = struct.unpack(f"{len(frames) // 2}h", frames)
                    if samples:
                        chunk = samples[:20000]
                        peak = max(abs(s) for s in chunk)
                        rms = (sum(s * s for s in chunk) / len(chunk)) ** 0.5
                        dynamic_range = 20 * (peak / max(rms, 1)) if rms > 0 else 0

                        metadata.append(MetadataFinding(
                            key="Peak Amplitude",
                            value=str(peak),
                            status="suspicious" if peak < 500 else "normal",
                        ))
                        metadata.append(MetadataFinding(
                            key="Dynamic Range (approx)",
                            value=f"{dynamic_range:.1f} dB",
                            status="suspicious" if dynamic_range < 6 else "normal",
                        ))

                        if peak < 500:
                            signals["ai_score"] += 12
                            evidence.append(
                                EvidenceItem(
                                    id="audio-low-amplitude",
                                    title="Very low peak amplitude",
                                    description=(
                                        f"Peak amplitude of {peak} (out of 32767) is abnormally low. "
                                        "Synthetic audio is sometimes generated at reduced volume "
                                        "before normalisation, leaving unnaturally quiet waveforms."
                                    ),
                                    severity=EvidenceSeverity.WARNING,
                                    category="Audio Forensics",
                                )
                            )
                        elif dynamic_range < 6:
                            signals["ai_score"] += 8
                            evidence.append(
                                EvidenceItem(
                                    id="audio-low-dynamic",
                                    title="Compressed dynamic range",
                                    description=(
                                        f"Dynamic range of {dynamic_range:.1f} dB is narrow. "
                                        "Heavily compressed or limiter-processed audio can indicate "
                                        "synthetic speech post-processing."
                                    ),
                                    severity=EvidenceSeverity.INFO,
                                    category="Audio Forensics",
                                )
                            )

        except Exception as exc:
            metadata.append(MetadataFinding(
                key="WAV Parse",
                value=f"Could not read ({exc})",
                status="suspicious",
            ))
            evidence.append(
                EvidenceItem(
                    id="audio-parse-error",
                    title="WAV file could not be fully parsed",
                    description=(
                        "The WAV header or frame data is malformed or uses an unsupported encoding. "
                        "Corrupted or non-standard files occasionally result from synthetic pipelines."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Audio Forensics",
                )
            )
            signals["manip_score"] += 10

    else:
        # Non-WAV formats: compressed audio (MP3, AAC, FLAC, OGG)
        metadata.append(MetadataFinding(
            key="Codec Analysis",
            value="Compressed format — deep spectral inspection requires ffmpeg",
            status="normal",
        ))

        # Heuristic: very small compressed files may be short synthetic clips
        if file_size < 30_000:
            signals["ai_score"] += 15
            evidence.append(
                EvidenceItem(
                    id="audio-small-compressed",
                    title="Very small compressed audio file",
                    description=(
                        f"File size of {file_size:,} bytes is unusually small for a compressed "
                        "audio file. Short synthetic speech clips are frequently this size."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Audio Forensics",
                )
            )
        elif file_size < 100_000:
            signals["ai_score"] += 5

    # ── ML model (authoritative voice-clone / deepfake signal) ────────────────
    heuristic_ai = min(80, signals["ai_score"])
    ml_models: list[dict] = []
    ml_result = detect_ai_audio(file_path)

    if ml_result is not None:
        ml_prob = ml_result["ai_probability"]
        ml_models.append(
            {
                "name": ml_result["model"],
                "architecture": "wav2vec2",
                "aiProbability": ml_prob,
                "label": ml_result.get("label", ""),
            }
        )
        metadata.append(
            MetadataFinding(
                key="ML Voice-Clone Detector",
                value=f"{ml_prob:.1f}% synthetic ({ml_result['model'].split('/')[-1]})",
                status="suspicious" if ml_prob >= 50 else "normal",
            )
        )
        # The wav2vec2 model is authoritative for audio.
        signals["ai_score"] = ml_prob

        if ml_prob >= 60:
            severity = EvidenceSeverity.CRITICAL if ml_prob >= 80 else EvidenceSeverity.HIGH
            evidence.insert(
                0,
                EvidenceItem(
                    id="audio-ml-detection",
                    title=f"Voice-clone model: {ml_prob:.0f}% likely synthetic",
                    description=(
                        f"A wav2vec2 deepfake-audio classifier ({ml_result['model']}) classified this "
                        f"clip as synthetic/cloned speech with {ml_prob:.0f}% confidence. This is the "
                        "primary model-based signal and outweighs the header heuristics."
                    ),
                    severity=severity,
                    category="Voice Cloning",
                ),
            )
        elif ml_prob <= 40:
            evidence = [e for e in evidence if e.id not in _SPECULATIVE_AUDIO_EVIDENCE]
            evidence.insert(
                0,
                EvidenceItem(
                    id="audio-ml-detection",
                    title=f"Voice-clone model: {100 - ml_prob:.0f}% likely authentic",
                    description=(
                        f"A wav2vec2 deepfake-audio classifier ({ml_result['model']}) classified this "
                        f"clip as authentic speech (only {ml_prob:.0f}% synthetic). Heuristic flags "
                        "that do not corroborate this have been suppressed."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="Voice Cloning",
                ),
            )
        else:
            evidence.insert(
                0,
                EvidenceItem(
                    id="audio-ml-detection",
                    title=f"Voice-clone model: inconclusive ({ml_prob:.0f}% synthetic)",
                    description=(
                        f"A wav2vec2 deepfake-audio classifier ({ml_result['model']}) returned a "
                        f"borderline {ml_prob:.0f}% synthetic score. Compression or background noise "
                        "can reduce model certainty."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Voice Cloning",
                ),
            )

    if not evidence:
        evidence.append(
            EvidenceItem(
                id="audio-basic",
                title="No significant audio anomalies detected",
                description=(
                    "WAV header, sample rate, channels, bit depth, and dynamic range all appear "
                    "within normal ranges for authentic recorded audio."
                ),
                severity=EvidenceSeverity.INFO,
                category="Audio Forensics",
            )
        )

    signals["ai_score"] = min(95, signals["ai_score"])
    signals["manip_score"] = min(60, signals["manip_score"])
    return {"evidence": evidence, "metadata": metadata, "signals": signals, "ml_models": ml_models}
