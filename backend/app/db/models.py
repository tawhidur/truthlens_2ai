from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.db.database import Base


class AnalysisRecord(Base):
    __tablename__ = "analyses"

    id = Column(String(36), primary_key=True)
    verification_id = Column(String(32), nullable=False, unique=True)
    file_name = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    file_size = Column(Integer, nullable=False, default=0)
    media_type = Column(String(16), nullable=False)
    status = Column(String(16), nullable=False, default="queued")
    verdict = Column(String(32), nullable=True)
    authenticity_score = Column(Float, nullable=True)
    ai_probability = Column(Float, nullable=True)
    manipulation_probability = Column(Float, nullable=True)
    deepfake_probability = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    explanation = Column(Text, nullable=True)
    report_json = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    completed_at = Column(DateTime(timezone=True), nullable=True)
