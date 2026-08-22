from __future__ import annotations

import io
import math
import os
from typing import Any

from PIL import Image, ExifTags, ImageChops, ImageEnhance
from PIL.Image import Image as PILImage

from app.models.schemas import EvidenceItem, EvidenceSeverity, MetadataFinding
from app.services.forensics.ml_detector import detect_ai_image

# Heuristic AI-evidence items that are speculative on their own. When the ML
# model is confident the image is authentic, these are suppressed to avoid
# contradicting the authoritative model verdict.
_SPECULATIVE_AI_EVIDENCE = {
    "img-exif-missing",
    "img-exif-partial",
    "img-ai-dimensions",
    "img-lossless-no-exif",
    "img-smooth-texture",
    "img-smooth-texture-mild",
    "img-large-no-exif",
}


def _exif_to_dict(image: PILImage) -> dict[str, Any]:
    raw = image.getexif()
    if not raw:
        return {}
    result: dict[str, Any] = {}
    for tag_id, value in raw.items():
        tag = ExifTags.TAGS.get(tag_id, tag_id)
        if isinstance(value, bytes):
            try:
                value = value.decode("utf-8", errors="ignore")
            except Exception:
                value = str(value)
        result[str(tag)] = value
    return result


def _compute_ela(img: PILImage, quality: int = 85) -> float:
    """
    Error Level Analysis: re-save at given JPEG quality and measure mean
    absolute difference. Higher values indicate possible manipulation or
    AI generation artifacts (non-JPEG images always score lower here).
    Returns mean pixel error in [0, 255].
    """
    try:
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=quality)
        buf.seek(0)
        resaved = Image.open(buf)
        diff = ImageChops.difference(img.convert("RGB"), resaved)
        enhanced = ImageEnhance.Brightness(diff).enhance(10)
        pixels = list(enhanced.getdata())
        mean_error = sum(sum(p) / 3 for p in pixels) / max(len(pixels), 1)
        return mean_error
    except Exception:
        return 0.0


def _laplacian_variance(img: PILImage, sample_step: int = 4) -> float:
    """
    Estimate noise level via variance of the Laplacian-like 4-neighbor
    differences. Low values → unnaturally smooth (diffusion model hallmark).
    """
    try:
        gray = img.convert("L")
        w, h = gray.size
        pix = gray.load()
        diffs: list[float] = []
        for y in range(1, h - 1, sample_step):
            for x in range(1, w - 1, sample_step):
                center = pix[x, y]
                lap = abs(4 * center - pix[x - 1, y] - pix[x + 1, y] - pix[x, y - 1] - pix[x, y + 1])
                diffs.append(lap)
        if not diffs:
            return 0.0
        mean = sum(diffs) / len(diffs)
        variance = sum((d - mean) ** 2 for d in diffs) / len(diffs)
        return variance
    except Exception:
        return 9999.0


def analyze_image(file_path: str) -> dict[str, Any]:
    """Run image forensic checks using Pillow."""
    evidence: list[EvidenceItem] = []
    metadata: list[MetadataFinding] = []
    signals = {
        "ai_score": 0.0,
        "manip_score": 0.0,
        "deepfake_score": 0.0,
    }

    with Image.open(file_path) as img:
        width, height = img.size
        mode = img.mode
        fmt = img.format or os.path.splitext(file_path)[1].lstrip(".").upper()
        exif = _exif_to_dict(img)

        metadata.append(MetadataFinding(key="Dimensions", value=f"{width} × {height}", status="normal"))
        metadata.append(MetadataFinding(key="Color Mode", value=mode, status="normal"))
        metadata.append(MetadataFinding(key="Format", value=fmt, status="normal"))

        make = exif.get("Make", "")
        model_cam = exif.get("Model", "")
        software = exif.get("Software", "")
        datetime_original = exif.get("DateTimeOriginal", exif.get("DateTime", ""))
        gps_info = exif.get("GPSInfo", "")
        copyright_ = exif.get("Copyright", exif.get("Artist", ""))

        # Genuine camera-capture provenance: make + model + a capture timestamp.
        # Generative models don't embed this; it's a strong authenticity signal
        # used below to dampen ML false positives on real photographs.
        camera_provenance = bool(make) and bool(model_cam) and bool(datetime_original)

        for key, value in [
            ("Camera Make", make or "Not found"),
            ("Camera Model", model_cam or "Not found"),
            ("Date Taken", str(datetime_original) if datetime_original else "Not found"),
            ("Software", str(software) if software else "Not found"),
            ("GPS Data", "Present" if gps_info else "Not found"),
            ("Copyright/Artist", str(copyright_) if copyright_ else "Not found"),
        ]:
            status = "normal" if value != "Not found" else "missing"
            metadata.append(MetadataFinding(key=key, value=str(value), status=status))

        # ── Metadata completeness ──────────────────────────────────────────────
        missing_exif = sum(1 for m in metadata if m.status == "missing")
        if missing_exif >= 4:
            signals["ai_score"] += 30
            evidence.append(
                EvidenceItem(
                    id="img-exif-missing",
                    title="Extensive EXIF metadata absent",
                    description=(
                        f"{missing_exif} expected EXIF fields (camera make, model, date, GPS, etc.) "
                        "are absent — strongly associated with AI-generated images that are never "
                        "captured by a real device."
                    ),
                    severity=EvidenceSeverity.HIGH,
                    category="Metadata",
                )
            )
        elif missing_exif >= 2:
            signals["ai_score"] += 15
            evidence.append(
                EvidenceItem(
                    id="img-exif-partial",
                    title="Partial EXIF metadata",
                    description=(
                        f"{missing_exif} expected EXIF fields are absent. "
                        "Partially-stripped metadata can indicate post-processing or AI generation."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Metadata",
                )
            )

        # ── AI software in EXIF ───────────────────────────────────────────────
        if software:
            software_lower = str(software).lower()
            ai_tools = [
                "midjourney", "dall-e", "stable diffusion", "firefly", "comfyui",
                "leonardo", "novelai", "dreamstudio", "invoke ai", "automatic1111",
                "a1111", "bing image creator", "adobe firefly", "playground ai",
                "runwayml", "pika", "imageai", "imagefx",
            ]
            matched = next((t for t in ai_tools if t in software_lower), None)
            if matched:
                signals["ai_score"] += 45
                evidence.append(
                    EvidenceItem(
                        id="img-ai-software",
                        title="AI generation software identified in metadata",
                        description=f"The EXIF Software field contains '{software}', a known generative AI tool.",
                        severity=EvidenceSeverity.CRITICAL,
                        category="AI Generation",
                    )
                )

        # ── Common AI output dimensions ────────────────────────────────────────
        ai_dims = {
            (512, 512), (768, 768), (1024, 1024), (1536, 1536), (2048, 2048),
            (512, 768), (768, 512), (768, 1024), (1024, 768),
            (512, 896), (896, 512), (832, 1216), (1216, 832),
            (1024, 1536), (1536, 1024),
        }
        if (width, height) in ai_dims or (height, width) in ai_dims:
            signals["ai_score"] += 20
            evidence.append(
                EvidenceItem(
                    id="img-ai-dimensions",
                    title="Common AI output dimensions",
                    description=(
                        f"Image dimensions ({width}×{height}) match common generative model "
                        "output sizes (e.g. Stable Diffusion, Midjourney, DALL-E)."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="AI Generation",
                )
            )

        # ── PNG format without EXIF (typical AI output) ───────────────────────
        if fmt in ("PNG", "WEBP") and not make and not model_cam and not datetime_original:
            signals["ai_score"] += 10
            evidence.append(
                EvidenceItem(
                    id="img-lossless-no-exif",
                    title="Lossless format with no camera metadata",
                    description=(
                        f"{fmt} format with no camera EXIF is a common signature of AI-generated "
                        "images exported directly from a generative pipeline."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="Metadata",
                )
            )

        # ── Compression / bytes-per-pixel ─────────────────────────────────────
        file_size = os.path.getsize(file_path)
        pixels = width * height
        if pixels > 0:
            bytes_per_pixel = file_size / pixels
            metadata.append(
                MetadataFinding(
                    key="Bytes per Pixel",
                    value=f"{bytes_per_pixel:.3f}",
                    status="normal" if bytes_per_pixel >= 0.05 else "suspicious",
                )
            )
            if bytes_per_pixel < 0.04 and file_size > 50_000:
                signals["manip_score"] += 20
                evidence.append(
                    EvidenceItem(
                        id="img-compression",
                        title="Aggressive compression detected",
                        description=(
                            f"Very low bytes-per-pixel ratio ({bytes_per_pixel:.3f}) indicates "
                            "heavy re-encoding that often accompanies image manipulation or "
                            "AI image post-processing."
                        ),
                        severity=EvidenceSeverity.WARNING,
                        category="Forensics",
                    )
                )
            elif bytes_per_pixel < 0.08 and file_size > 50_000:
                signals["manip_score"] += 8
                evidence.append(
                    EvidenceItem(
                        id="img-compression-mild",
                        title="Notable compression ratio",
                        description=(
                            f"Bytes-per-pixel ratio of {bytes_per_pixel:.3f} is lower than typical "
                            "unedited captures, suggesting possible re-encoding."
                        ),
                        severity=EvidenceSeverity.INFO,
                        category="Forensics",
                    )
                )

        # ── Error Level Analysis (ELA) ────────────────────────────────────────
        if fmt in ("JPEG", "JPG") or file_path.lower().endswith((".jpg", ".jpeg")):
            ela_score = _compute_ela(img)
            metadata.append(
                MetadataFinding(
                    key="ELA Score",
                    value=f"{ela_score:.1f}",
                    status="suspicious" if ela_score > 12 else "normal",
                )
            )
            if ela_score > 18:
                signals["manip_score"] += 25
                evidence.append(
                    EvidenceItem(
                        id="img-ela-high",
                        title="Error Level Analysis indicates manipulation",
                        description=(
                            f"ELA score of {ela_score:.1f} is elevated. Re-encoded or composited "
                            "regions exhibit higher quantization error than an unedited JPEG, "
                            "a strong indicator of localized manipulation."
                        ),
                        severity=EvidenceSeverity.HIGH,
                        category="Forensics",
                    )
                )
            elif ela_score > 12:
                signals["manip_score"] += 12
                evidence.append(
                    EvidenceItem(
                        id="img-ela-moderate",
                        title="Moderate ELA elevation",
                        description=(
                            f"ELA score of {ela_score:.1f} is above baseline. This may indicate "
                            "selective editing or multiple JPEG re-saves."
                        ),
                        severity=EvidenceSeverity.WARNING,
                        category="Forensics",
                    )
                )

        # ── Laplacian noise / texture smoothness ──────────────────────────────
        lap_var = _laplacian_variance(img)
        metadata.append(
            MetadataFinding(
                key="Texture Variance (Laplacian)",
                value=f"{lap_var:.1f}",
                status="suspicious" if lap_var < 80 else "normal",
            )
        )
        if lap_var < 40:
            signals["ai_score"] += 20
            evidence.append(
                EvidenceItem(
                    id="img-smooth-texture",
                    title="Exceptionally smooth texture",
                    description=(
                        f"Laplacian variance of {lap_var:.1f} is very low, indicating near-perfect "
                        "surface smoothness. Diffusion models produce unnaturally smooth gradients "
                        "absent in camera-captured images."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="AI Generation",
                )
            )
        elif lap_var < 80:
            signals["ai_score"] += 10
            evidence.append(
                EvidenceItem(
                    id="img-smooth-texture-mild",
                    title="Below-average image texture noise",
                    description=(
                        f"Laplacian variance of {lap_var:.1f} is lower than typical photographic "
                        "captures, suggesting possible synthetic or heavily post-processed content."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="AI Generation",
                )
            )

        # ── Square aspect ratio (common AI default) ───────────────────────────
        aspect = width / height if height else 1
        if math.isclose(aspect, 1.0, rel_tol=0.01) and width >= 512:
            signals["ai_score"] += 5

        # ── Suspiciously large resolution with no EXIF ────────────────────────
        if width >= 2048 and height >= 2048 and not make and not model_cam:
            signals["ai_score"] += 10
            evidence.append(
                EvidenceItem(
                    id="img-large-no-exif",
                    title="High-resolution image with no camera provenance",
                    description=(
                        f"{width}×{height} image lacks any camera make/model EXIF data. "
                        "AI upscaling pipelines and generative models often produce "
                        "large images without device-level metadata."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="Metadata",
                )
            )

    # ── ML model (authoritative AI signal) ────────────────────────────────────
    heuristic_ai = min(95, signals["ai_score"])
    ml_models: list[dict] = []
    ml_result = detect_ai_image(file_path)

    if ml_result is not None:
        ml_prob = ml_result["ai_probability"]
        per_model = ml_result.get("per_model", {})
        detail = ", ".join(f"{k}={v:.0f}%" for k, v in per_model.items())
        for short, prob in per_model.items():
            ml_models.append(
                {"name": short, "architecture": "SwinV2", "aiProbability": prob, "label": ""}
            )
        metadata.append(
            MetadataFinding(
                key="ML AI Detector",
                value=f"{ml_prob:.1f}% AI [{detail}]" if detail else f"{ml_prob:.1f}% AI",
                status="suspicious" if ml_prob >= 50 else "normal",
            )
        )

        # The ensemble is authoritative — it fully determines the AI score.
        # A hard EXIF "AI software" match (camera metadata naming a generator)
        # can still force the score upward, since that is direct provenance.
        ai_software_named = any(e.id == "img-ai-software" for e in evidence)
        exif_override = heuristic_ai if ai_software_named else 0.0
        effective_ml = ml_prob

        # Calibration: genuine camera provenance strongly indicates an authentic
        # capture. Dampen the ML AI score (real cameras embed make/model/datetime
        # that generators do not), unless EXIF explicitly names an AI generator.
        if camera_provenance and not ai_software_named:
            effective_ml = ml_prob * 0.35
            metadata.append(
                MetadataFinding(
                    key="Camera Provenance",
                    value=f"Verified ({make} {model_cam})",
                    status="normal",
                )
            )

        signals["ai_score"] = max(effective_ml, exif_override)
        ml_prob = round(signals["ai_score"], 1)

        if ml_prob >= 60:
            severity = EvidenceSeverity.CRITICAL if ml_prob >= 80 else EvidenceSeverity.HIGH
            evidence.insert(
                0,
                EvidenceItem(
                    id="img-ml-detection",
                    title=f"AI detection ensemble: {ml_prob:.0f}% likely AI-generated",
                    description=(
                        f"A benchmarked ensemble of neural detectors ({detail or ml_result['model']}) "
                        f"classified this image as AI-generated with an average {ml_prob:.0f}% confidence. "
                        "This is the primary, model-based signal and outweighs individual heuristics."
                    ),
                    severity=severity,
                    category="AI Generation",
                ),
            )
        elif ml_prob <= 40:
            # Ensemble is confident the image is authentic — suppress speculative
            # heuristic AI flags so the report does not contradict itself.
            evidence = [e for e in evidence if e.id not in _SPECULATIVE_AI_EVIDENCE]
            evidence.insert(
                0,
                EvidenceItem(
                    id="img-ml-detection",
                    title=f"AI detection ensemble: {100 - ml_prob:.0f}% likely authentic",
                    description=(
                        f"A benchmarked ensemble of neural detectors ({detail or ml_result['model']}) "
                        f"classified this image as authentic (only {ml_prob:.0f}% AI on average). "
                        "Heuristic flags that do not corroborate this result have been suppressed."
                    ),
                    severity=EvidenceSeverity.INFO,
                    category="AI Generation",
                ),
            )
        else:
            # Genuine model uncertainty (often heavy compression).
            evidence.insert(
                0,
                EvidenceItem(
                    id="img-ml-detection",
                    title=f"AI detection ensemble: inconclusive ({ml_prob:.0f}% AI)",
                    description=(
                        f"A benchmarked ensemble of neural detectors ({detail or ml_result['model']}) "
                        f"returned a borderline average of {ml_prob:.0f}% AI. Heavy compression "
                        "(e.g. messaging-app re-encoding) can obscure the signals these models rely on."
                    ),
                    severity=EvidenceSeverity.WARNING,
                    category="AI Generation",
                ),
            )

    # ── Fallback clean result ─────────────────────────────────────────────────
    if not evidence:
        evidence.append(
            EvidenceItem(
                id="img-clean",
                title="No significant anomalies detected",
                description=(
                    "Image forensics found no strong AI-generation or manipulation indicators. "
                    "EXIF data, compression ratios, ELA, and texture analysis all appear consistent "
                    "with an authentic photographic capture."
                ),
                severity=EvidenceSeverity.INFO,
                category="Forensics",
            )
        )

    signals["ai_score"] = min(95, signals["ai_score"])
    signals["manip_score"] = min(90, signals["manip_score"])
    signals["deepfake_score"] = min(35, signals["deepfake_score"])

    return {"evidence": evidence, "metadata": metadata, "signals": signals, "ml_models": ml_models}
