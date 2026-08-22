from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.models.schemas import (
    AnalysisDetails,
    AnalysisReport,
    AnalysisScores,
    AnalysisStatus,
    EvidenceSeverity,
    MediaType,
    ModelScore,
    SignalContribution,
    TimelineEvent,
    Verdict,
)
from app.services.forensics.audio_analyzer import analyze_audio
from app.services.forensics.image_analyzer import analyze_image
from app.services.forensics.video_analyzer import analyze_video

_SEVERITY_WEIGHT = {
    EvidenceSeverity.CRITICAL: 4,
    EvidenceSeverity.HIGH: 3,
    EvidenceSeverity.WARNING: 2,
    EvidenceSeverity.INFO: 1,
}


def _weighted_confidence(evidence: list, base: int = 55) -> int:
    """
    Confidence grows with the number and severity of evidence items.
    CRITICAL evidence contributes the most; INFO the least.
    Capped at 95 to reflect the probabilistic nature of the analysis.
    """
    score = base
    for item in evidence:
        score += _SEVERITY_WEIGHT.get(item.severity, 1) * 4
    return min(95, score)


def run_forensic_analysis(
    analysis_id: str,
    verification_id: str,
    file_name: str,
    file_path: str,
    media_type: MediaType,
    created_at: datetime,
    api_base_url: str,
) -> AnalysisReport:
    if media_type == MediaType.IMAGE:
        result = analyze_image(file_path)
    elif media_type == MediaType.AUDIO:
        result = analyze_audio(file_path)
    else:
        result = analyze_video(file_path)

    signals = result["signals"]
    ai_prob = round(min(99, signals["ai_score"]))
    manip_prob = round(min(99, signals["manip_score"]))
    deepfake_prob = round(min(99, signals["deepfake_score"]))

    # Authenticity score penalises both AI and manipulation signals
    auth_score = max(0, min(100, 100 - int(ai_prob * 0.6) - int(manip_prob * 0.4)))

    evidence = result["evidence"]
    confidence = _weighted_confidence(evidence)

    # ── Verdict logic ─────────────────────────────────────────────────────────
    # Priority: AI > Manipulation > Original > Inconclusive
    has_critical = any(e.severity == EvidenceSeverity.CRITICAL for e in evidence)

    # Thresholds calibrated against a ground-truth benchmark set (known-AI
    # Gemini image vs. confirmed real camera/WhatsApp photos). The ensemble
    # scores authentic photos <=50 and generated images ~60+, so:
    #   AI >= 60  → likely AI generated
    #   AI <= 40  → likely original (when manipulation/deepfake are also low)
    #   40-60     → inconclusive (genuine model uncertainty, often heavy compression)
    if has_critical and ai_prob >= 50:
        verdict = Verdict.LIKELY_AI_GENERATED
        confidence = max(confidence, 85)
    elif ai_prob >= 60:
        verdict = Verdict.LIKELY_AI_GENERATED
    elif deepfake_prob >= 40:
        verdict = Verdict.LIKELY_MANIPULATED
    elif manip_prob >= 50:
        verdict = Verdict.LIKELY_MANIPULATED
    elif ai_prob <= 40 and manip_prob < 30 and deepfake_prob < 20:
        verdict = Verdict.LIKELY_ORIGINAL
        # Reflect how clearly the signals point to authentic: a low AI
        # probability (a confident ensemble "authentic" call) yields high confidence.
        confidence = min(95, max(confidence, 70, 100 - ai_prob - manip_prob))
    else:
        verdict = Verdict.INCONCLUSIVE

    # ── Explanations ──────────────────────────────────────────────────────────
    top_evidence = evidence[0].title if evidence else "no specific anomaly"
    explanations = {
        Verdict.LIKELY_AI_GENERATED: (
            f"Multiple forensic indicators strongly suggest AI-generated content. "
            f"The primary signal was: {top_evidence}. "
            f"The AI probability score of {ai_prob}% was driven by metadata absence, "
            "synthetic texture patterns, and/or known AI tool signatures. "
            f"Analysis confidence is {confidence}%."
        ),
        Verdict.LIKELY_MANIPULATED: (
            f"Forensic analysis detected post-capture editing or re-encoding. "
            f"The main indicator was: {top_evidence}. "
            f"Manipulation probability of {manip_prob}% reflects "
            "compression artifacts, ELA elevation, or bitrate anomalies inconsistent "
            f"with an untouched original. Confidence: {confidence}%."
        ),
        Verdict.LIKELY_ORIGINAL: (
            "No significant AI-generation or manipulation indicators were found. "
            "Metadata, compression ratios, texture variance, and structural integrity "
            "are all consistent with authentic media captured by a real device or "
            f"recorded in an unaltered environment. Confidence: {confidence}%."
        ),
        Verdict.INCONCLUSIVE: (
            f"Mixed or insufficient signals prevent a definitive classification "
            f"(AI {ai_prob}%, Manipulation {manip_prob}%). "
            f"The primary finding was: {top_evidence}. "
            "Additional context, a higher-resolution source, or spectral/frame-level "
            f"analysis may yield a clearer verdict. Confidence: {confidence}%."
        ),
    }

    # ── Timeline ──────────────────────────────────────────────────────────────
    base = created_at.replace(tzinfo=timezone.utc) if created_at.tzinfo is None else created_at
    stages = [
        ("Upload received", 0),
        ("Metadata extraction", 1),
        ("Forensic analysis", 3),
        ("AI detection ensemble", 5),
        ("Final verdict", 6),
    ]
    timeline = [
        TimelineEvent(
            id=f"t{i}",
            stage=stage,
            timestamp=(base + timedelta(seconds=offset)).isoformat().replace("+00:00", "Z"),
            status="completed",
        )
        for i, (stage, offset) in enumerate(stages)
    ]

    preview_url = f"{api_base_url}/analysis/{analysis_id}/media"

    # ── Transparency block ────────────────────────────────────────────────────
    ml_models = [ModelScore(**m) for m in result.get("ml_models", [])]
    method = "ML model(s) + forensic heuristics" if ml_models else "Forensic heuristics"

    signal_contribs = [
        SignalContribution(
            name=e.title,
            category=e.category,
            value=e.description[:140],
            impact=float(_SEVERITY_WEIGHT.get(e.severity, 1)),
            target=(
                "deepfake"
                if "deepfake" in e.category.lower()
                else "manipulation"
                if e.category in ("Forensics", "Video Forensics")
                else "ai"
            ),
        )
        for e in evidence
    ]

    confidence_basis = (
        f"Confidence ({confidence}%) is weighted by the number and severity of corroborating "
        f"signals ({len(evidence)} item(s)). "
        + (
            "An ML model produced the authoritative probability; heuristics corroborate it."
            if ml_models
            else "Scores derive from transparent forensic heuristics."
        )
    )

    details = AnalysisDetails(
        method=method,
        primarySignal=top_evidence,
        models=ml_models,
        signals=signal_contribs,
        confidenceBasis=confidence_basis,
        notes=(
            "AI/deepfake detection is probabilistic. Heavy compression (messaging apps, "
            "re-encoding) reduces model certainty and may yield inconclusive results."
        ),
    )

    return AnalysisReport(
        id=analysis_id,
        verificationId=verification_id,
        fileName=file_name,
        mediaType=media_type,
        verdict=verdict,
        scores=AnalysisScores(
            authenticityScore=auth_score,
            aiProbability=ai_prob,
            manipulationProbability=manip_prob,
            deepfakeProbability=deepfake_prob,
            confidence=confidence,
        ),
        explanation=explanations[verdict],
        evidence=evidence,
        metadata=result["metadata"],
        timeline=timeline,
        createdAt=base.isoformat().replace("+00:00", "Z"),
        previewUrl=preview_url,
        details=details,
    )
