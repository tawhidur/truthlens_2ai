export type MediaType = "image" | "audio" | "video";

export type Verdict =
  | "likely_original"
  | "likely_ai_generated"
  | "likely_manipulated"
  | "inconclusive";

export type EvidenceSeverity = "info" | "warning" | "high" | "critical";

export interface EvidenceItem {
  id: string;
  title: string;
  description: string;
  severity: EvidenceSeverity;
  category: string;
}

export interface MetadataFinding {
  key: string;
  value: string;
  status: "normal" | "suspicious" | "missing";
}

export interface TimelineEvent {
  id: string;
  stage: string;
  timestamp: string;
  status: "completed" | "running" | "pending";
}

export interface AnalysisScores {
  authenticityScore: number;
  aiProbability: number;
  manipulationProbability: number;
  deepfakeProbability: number;
  confidence: number;
}

export interface ModelScore {
  name: string;
  architecture: string;
  aiProbability: number;
  label: string;
}

export interface SignalContribution {
  name: string;
  category: string;
  value: string;
  impact: number;
  target: "ai" | "manipulation" | "deepfake";
}

export interface AnalysisDetails {
  method: string;
  primarySignal: string;
  models: ModelScore[];
  signals: SignalContribution[];
  confidenceBasis: string;
  notes?: string | null;
}

export interface AnalysisReport {
  id: string;
  verificationId: string;
  fileName: string;
  mediaType: MediaType;
  verdict: Verdict;
  scores: AnalysisScores;
  explanation: string;
  evidence: EvidenceItem[];
  metadata: MetadataFinding[];
  timeline: TimelineEvent[];
  createdAt: string;
  previewUrl?: string;
  details?: AnalysisDetails | null;
}

export interface TokenResponse {
  accessToken: string;
  tokenType: string;
  email: string;
  expiresInMinutes: number;
}

export interface UploadResponse {
  analysisId: string;
  status: "queued" | "processing" | "completed" | "failed";
}

export interface AnalysisListItem {
  id: string;
  fileName: string;
  mediaType: MediaType;
  verdict: Verdict | null;
  status: UploadResponse["status"];
  confidence: number | null;
  createdAt: string;
}

export interface DashboardStats {
  totalScans: number;
  scansThisMonth: number;
  scansLimit: number;
  avgConfidence: number;
  plan: string;
}

export interface AdminStats {
  totalUsers: number;
  totalScans: number;
  completedScans: number;
  failedScans: number;
  revenue: number;
  verdictBreakdown: Record<string, number>;
  systemHealth: string;
}

export const VERDICT_LABELS: Record<Verdict, string> = {
  likely_original: "Likely Original",
  likely_ai_generated: "Likely AI Generated",
  likely_manipulated: "Likely Manipulated",
  inconclusive: "Inconclusive",
};

export const ACCEPTED_FILE_TYPES: Record<MediaType, string[]> = {
  image: [".jpg", ".jpeg", ".png", ".webp", ".heic"],
  audio: [".mp3", ".wav", ".aac", ".flac"],
  video: [".mp4", ".mov", ".avi", ".mkv"],
};

export const ACCEPTED_MIME_TYPES = [
  "image/jpeg",
  "image/png",
  "image/webp",
  "image/heic",
  "audio/mpeg",
  "audio/wav",
  "audio/aac",
  "audio/flac",
  "video/mp4",
  "video/quicktime",
  "video/x-msvideo",
  "video/x-matroska",
];
