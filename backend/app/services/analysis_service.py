from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.db.database import get_db
from app.db.models import AnalysisRecord
from app.models.schemas import (
    AnalysisListItem,
    AnalysisReport,
    AnalysisStatus,
    DashboardStats,
    MediaType,
    UploadResponse,
    Verdict,
)
from app.services.forensics.engine import run_forensic_analysis


def detect_media_type(filename: str, content_type: Optional[str]) -> MediaType:
    ext = Path(filename).suffix.lower()
    image_exts = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
    audio_exts = {".mp3", ".wav", ".aac", ".flac"}
    video_exts = {".mp4", ".mov", ".avi", ".mkv"}

    if content_type:
        if content_type.startswith("image/"):
            return MediaType.IMAGE
        if content_type.startswith("audio/"):
            return MediaType.AUDIO
        if content_type.startswith("video/"):
            return MediaType.VIDEO

    if ext in image_exts:
        return MediaType.IMAGE
    if ext in audio_exts:
        return MediaType.AUDIO
    if ext in video_exts:
        return MediaType.VIDEO

    return MediaType.IMAGE


def create_analysis(
    analysis_id: str,
    file_name: str,
    file_path: str,
    file_size: int,
    media_type: MediaType,
) -> str:
    verification_id = f"TL-{datetime.now(timezone.utc).strftime('%Y')}-{analysis_id[:8].upper()}"

    with get_db() as db:
        record = AnalysisRecord(
            id=analysis_id,
            verification_id=verification_id,
            file_name=file_name,
            file_path=file_path,
            file_size=file_size,
            media_type=media_type.value,
            status=AnalysisStatus.QUEUED.value,
        )
        db.add(record)

    thread = threading.Thread(
        target=_process_analysis,
        args=(analysis_id,),
        daemon=True,
    )
    thread.start()
    return analysis_id


def _process_analysis(analysis_id: str) -> None:
    with get_db() as db:
        record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
        if not record:
            return
        record.status = AnalysisStatus.PROCESSING.value
        verification_id = record.verification_id
        file_name = record.file_name
        file_path = record.file_path
        media_type = MediaType(record.media_type)
        created_at = record.created_at

    try:
        report = run_forensic_analysis(
            analysis_id=analysis_id,
            verification_id=verification_id,
            file_name=file_name,
            file_path=file_path,
            media_type=media_type,
            created_at=created_at,
            api_base_url=settings.public_api_url,
        )

        with get_db() as db:
            record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
            if not record:
                return
            record.status = AnalysisStatus.COMPLETED.value
            record.verdict = report.verdict.value
            record.authenticity_score = report.scores.authenticityScore
            record.ai_probability = report.scores.aiProbability
            record.manipulation_probability = report.scores.manipulationProbability
            record.deepfake_probability = report.scores.deepfakeProbability
            record.confidence = report.scores.confidence
            record.explanation = report.explanation
            record.report_json = report.model_dump_json()
            record.completed_at = datetime.now(timezone.utc)
    except Exception as exc:
        with get_db() as db:
            record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
            if record:
                record.status = AnalysisStatus.FAILED.value
                record.error_message = str(exc)


def get_status(analysis_id: str) -> Optional[UploadResponse]:
    with get_db() as db:
        record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
        if not record:
            return None
        return UploadResponse(
            analysisId=analysis_id,
            status=AnalysisStatus(record.status),
        )


def get_report(analysis_id: str) -> Optional[AnalysisReport]:
    with get_db() as db:
        record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
        if not record:
            return None
        if record.status != AnalysisStatus.COMPLETED.value or not record.report_json:
            return None
        return AnalysisReport.model_validate_json(record.report_json)


def get_file_path(analysis_id: str) -> Optional[str]:
    with get_db() as db:
        record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
        if not record or not Path(record.file_path).exists():
            return None
        return record.file_path


def list_analyses(limit: int = 50) -> list[AnalysisListItem]:
    with get_db() as db:
        records = (
            db.query(AnalysisRecord)
            .order_by(AnalysisRecord.created_at.desc())
            .limit(limit)
            .all()
        )
        items = []
        for r in records:
            items.append(
                AnalysisListItem(
                    id=r.id,
                    fileName=r.file_name,
                    mediaType=MediaType(r.media_type),
                    verdict=Verdict(r.verdict) if r.verdict else None,
                    status=AnalysisStatus(r.status),
                    confidence=r.confidence,
                    createdAt=r.created_at.isoformat().replace("+00:00", "Z"),
                )
            )
        return items


def _as_utc(dt: datetime) -> datetime:
    """Normalise possibly-naive DB timestamps to timezone-aware UTC."""
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def get_dashboard_stats() -> DashboardStats:
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    with get_db() as db:
        all_records = db.query(AnalysisRecord).all()
        total = len(all_records)
        month_count = sum(
            1 for r in all_records if r.created_at and _as_utc(r.created_at) >= month_start
        )
        completed = [r for r in all_records if r.confidence is not None]
        avg_confidence = (
            round(sum(r.confidence for r in completed) / len(completed))
            if completed
            else 0
        )

    return DashboardStats(
        totalScans=total,
        scansThisMonth=month_count,
        scansLimit=settings.free_scans_per_month,
        avgConfidence=avg_confidence,
        plan="Free",
    )


def get_admin_stats() -> dict:
    with get_db() as db:
        records = db.query(AnalysisRecord).all()
        completed = [r for r in records if r.status == AnalysisStatus.COMPLETED.value]
        failed = [r for r in records if r.status == AnalysisStatus.FAILED.value]
        verdicts = {}
        for r in completed:
            if r.verdict:
                verdicts[r.verdict] = verdicts.get(r.verdict, 0) + 1

        return {
            "totalUsers": 1,
            "totalScans": len(records),
            "completedScans": len(completed),
            "failedScans": len(failed),
            "revenue": 0,
            "verdictBreakdown": verdicts,
            "systemHealth": "healthy",
        }


def answer_forensic_question(question: str, report: AnalysisReport) -> str:
    q = question.lower()
    scores = report.scores
    verdict_label = report.verdict.value.replace("_", " ").title()

    # ── Why was this flagged / what triggered detection ───────────────────────
    if any(kw in q for kw in ["why", "flag", "trigger", "reason", "what caused"]):
        critical = [e for e in report.evidence if e.severity in ("critical", "high")]
        if critical:
            items = "; ".join(f"{e.title} ({e.category})" for e in critical[:3])
            return (
                f"This content was flagged primarily due to high-severity findings: {items}. "
                f"AI probability reached {scores.aiProbability}% with {scores.confidence}% confidence. "
                f"{report.explanation}"
            )
        top = report.evidence[0] if report.evidence else None
        if top:
            return (
                f"The primary factor was: {top.title} — {top.description} "
                f"Overall AI probability: {scores.aiProbability}%, confidence: {scores.confidence}%."
            )

    # ── Evidence / score breakdown ────────────────────────────────────────────
    if any(kw in q for kw in ["evidence", "score", "influence", "breakdown", "contribut"]):
        lines = [f"• {e.title} [{e.severity.upper()}] — {e.category}" for e in report.evidence]
        listing = "\n".join(lines) if lines else "None found."
        return (
            f"Evidence contributing to the verdict ({verdict_label}, {scores.confidence}% confidence):\n"
            f"{listing}\n"
            f"AI probability: {scores.aiProbability}%  |  Manipulation: {scores.manipulationProbability}%  "
            f"|  Deepfake: {scores.deepfakeProbability}%  |  Authenticity: {scores.authenticityScore}%."
        )

    # ── Metadata analysis ─────────────────────────────────────────────────────
    if "metadata" in q or "exif" in q:
        suspicious = [m for m in report.metadata if m.status in ("suspicious", "missing")]
        normal = [m for m in report.metadata if m.status == "normal"]
        if suspicious:
            fields = ", ".join(f"{m.key} ({m.status})" for m in suspicious)
            return (
                f"{len(suspicious)} metadata field(s) were flagged as suspicious or missing: {fields}. "
                f"{len(normal)} field(s) appeared normal. "
                "Missing or stripped EXIF data is a strong indicator of AI-generated or re-exported images."
            )
        return (
            f"All {len(normal)} metadata fields appear normal. "
            "Camera make/model, date, and software fields are consistent with authentic capture."
        )

    # ── Confidence explanation ────────────────────────────────────────────────
    if any(kw in q for kw in ["confidence", "certain", "reliable", "accurate", "sure"]):
        weight_map = {"critical": 4, "high": 3, "warning": 2, "info": 1}
        total_weight = sum(weight_map.get(e.severity, 1) for e in report.evidence)
        return (
            f"The analysis confidence is {scores.confidence}%. "
            f"Confidence is calculated from the number and severity of evidence items found "
            f"({len(report.evidence)} item(s), combined weight: {total_weight}). "
            "A score above 85% indicates multiple strong, corroborating forensic signals. "
            "Results are probabilistic and should not be treated as definitive proof."
        )

    # ── Authenticity score ────────────────────────────────────────────────────
    if any(kw in q for kw in ["authentic", "original", "real", "genuine"]):
        return (
            f"The authenticity score is {scores.authenticityScore}/100. "
            f"This is derived from the AI probability ({scores.aiProbability}%) and "
            f"manipulation probability ({scores.manipulationProbability}%). "
            f"The overall verdict is '{verdict_label}' with {scores.confidence}% confidence."
        )

    # ── Manipulation-specific questions ──────────────────────────────────────
    if any(kw in q for kw in ["manipulat", "edit", "tamper", "alter", "splice"]):
        return (
            f"The manipulation probability is {scores.manipulationProbability}%. "
            + (
                "Evidence of post-processing includes: "
                + "; ".join(e.title for e in report.evidence if e.category in ("Forensics", "Video Forensics"))
                if any(e.category in ("Forensics", "Video Forensics") for e in report.evidence)
                else "No strong manipulation indicators were found in the forensic checks."
            )
        )

    # ── Deepfake question ─────────────────────────────────────────────────────
    if any(kw in q for kw in ["deepfake", "face swap", "synthetic face", "face replace"]):
        return (
            f"The deepfake probability is {scores.deepfakeProbability}%. "
            "Frame-level deepfake detection (facial landmark alignment, blending boundary analysis) "
            "requires an OpenCV/PyTorch pipeline. The current score is based on container metadata, "
            "resolution heuristics, and compression patterns. "
            + (
                "Some evidence items suggest potential deepfake characteristics: "
                + "; ".join(e.title for e in report.evidence if "deepfake" in e.category.lower() or "deepfake" in e.id)
                if any("deepfake" in e.category.lower() or "deepfake" in e.id for e in report.evidence)
                else "No specific deepfake indicators were triggered."
            )
        )

    # ── General / fallback ────────────────────────────────────────────────────
    return (
        f"Analysis of '{report.fileName}' is complete. "
        f"Verdict: {verdict_label} | AI probability: {scores.aiProbability}% | "
        f"Manipulation: {scores.manipulationProbability}% | Deepfake: {scores.deepfakeProbability}% | "
        f"Authenticity: {scores.authenticityScore}% | Confidence: {scores.confidence}%.\n"
        f"{report.explanation}"
    )
