from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class MediaType(str, Enum):
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"


class Verdict(str, Enum):
    LIKELY_ORIGINAL = "likely_original"
    LIKELY_AI_GENERATED = "likely_ai_generated"
    LIKELY_MANIPULATED = "likely_manipulated"
    INCONCLUSIVE = "inconclusive"


VERDICT_LABELS = {
    Verdict.LIKELY_ORIGINAL: "Likely Original",
    Verdict.LIKELY_AI_GENERATED: "Likely AI Generated",
    Verdict.LIKELY_MANIPULATED: "Likely Manipulated",
    Verdict.INCONCLUSIVE: "Inconclusive",
}


class AnalysisStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class EvidenceSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    HIGH = "high"
    CRITICAL = "critical"


class EvidenceItem(BaseModel):
    id: str
    title: str
    description: str
    severity: EvidenceSeverity
    category: str


class MetadataFinding(BaseModel):
    key: str
    value: str
    status: str


class TimelineEvent(BaseModel):
    id: str
    stage: str
    timestamp: str
    status: str


class AnalysisScores(BaseModel):
    authenticityScore: float = Field(ge=0, le=100)
    aiProbability: float = Field(ge=0, le=100)
    manipulationProbability: float = Field(ge=0, le=100)
    deepfakeProbability: float = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=100)


class ModelScore(BaseModel):
    """A single ML model's contribution to the verdict (transparency)."""
    name: str
    architecture: str = ""
    aiProbability: float = Field(ge=0, le=100)
    label: str = ""


class SignalContribution(BaseModel):
    """A single forensic signal and how it influenced the score."""
    name: str
    category: str
    value: str
    impact: float  # points added to the relevant score
    target: str    # "ai" | "manipulation" | "deepfake"


class AnalysisDetails(BaseModel):
    """Full transparency block: how the verdict was reached."""
    method: str                       # e.g. "ML ensemble + forensic heuristics"
    primarySignal: str = ""
    models: list[ModelScore] = []
    signals: list[SignalContribution] = []
    confidenceBasis: str = ""
    notes: Optional[str] = None


class AnalysisReport(BaseModel):
    id: str
    verificationId: str
    fileName: str
    mediaType: MediaType
    verdict: Verdict
    scores: AnalysisScores
    explanation: str
    evidence: list[EvidenceItem]
    metadata: list[MetadataFinding]
    timeline: list[TimelineEvent]
    createdAt: str
    previewUrl: Optional[str] = None
    details: Optional[AnalysisDetails] = None


class UploadResponse(BaseModel):
    analysisId: str
    status: AnalysisStatus


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    accessToken: str
    tokenType: str = "bearer"
    email: str
    expiresInMinutes: int


class AnalysisListItem(BaseModel):
    id: str
    fileName: str
    mediaType: MediaType
    verdict: Optional[Verdict] = None
    status: AnalysisStatus
    confidence: Optional[float] = None
    createdAt: str


class DashboardStats(BaseModel):
    totalScans: int
    scansThisMonth: int
    scansLimit: int
    avgConfidence: int
    plan: str
