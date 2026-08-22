import type {
  AnalysisReport,
  AnalysisListItem,
  DashboardStats,
  AdminStats,
  UploadResponse,
  TokenResponse,
} from "@/types/analysis";
import { getToken } from "@/lib/auth";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const text = await response.text().catch(() => "");
    throw new Error(text || `Request failed (${response.status})`);
  }
  return response.json();
}

export async function uploadMedia(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/analysis/upload`, {
    method: "POST",
    body: formData,
  });

  return handleResponse(response);
}

export async function getAnalysisStatus(
  analysisId: string
): Promise<UploadResponse> {
  const response = await fetch(`${API_BASE}/analysis/${analysisId}/status`);
  return handleResponse(response);
}

export async function getAnalysisReport(
  analysisId: string
): Promise<AnalysisReport> {
  const response = await fetch(`${API_BASE}/analysis/${analysisId}/report`);
  return handleResponse(response);
}

export async function pollUntilComplete(
  analysisId: string,
  onProgress?: (status: UploadResponse) => void,
  maxAttempts = 60,
  intervalMs = 1000
): Promise<UploadResponse> {
  for (let i = 0; i < maxAttempts; i++) {
    const status = await getAnalysisStatus(analysisId);
    onProgress?.(status);

    if (status.status === "completed") return status;
    if (status.status === "failed") {
      throw new Error("Analysis failed. Please try again.");
    }

    await new Promise((r) => setTimeout(r, intervalMs));
  }
  throw new Error("Analysis timed out. Please check the report page later.");
}

export async function listAnalyses(): Promise<AnalysisListItem[]> {
  const response = await fetch(`${API_BASE}/analysis`);
  return handleResponse(response);
}

export async function getDashboardStats(): Promise<DashboardStats> {
  const response = await fetch(`${API_BASE}/analysis/stats/dashboard`);
  return handleResponse(response);
}

export async function adminLogin(
  email: string,
  password: string
): Promise<TokenResponse> {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (response.status === 401) {
    throw new Error("Invalid email or password");
  }
  return handleResponse(response);
}

export async function getAdminStats(): Promise<AdminStats> {
  const token = getToken();
  const response = await fetch(`${API_BASE}/analysis/stats/admin`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (response.status === 401) {
    throw new Error("UNAUTHORIZED");
  }
  return handleResponse(response);
}

export async function askForensicAssistant(
  analysisId: string,
  question: string
): Promise<{ answer: string }> {
  const response = await fetch(`${API_BASE}/analysis/${analysisId}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  return handleResponse(response);
}

export function getPdfDownloadUrl(analysisId: string): string {
  return `${API_BASE}/analysis/${analysisId}/pdf`;
}

export function getMediaUrl(analysisId: string): string {
  return `${API_BASE}/analysis/${analysisId}/media`;
}

export function answerSampleQuestion(question: string): string {
  const q = question.toLowerCase();
  if (q.includes("why") && q.includes("flag")) {
    return "This sample was flagged due to diffusion artifacts and missing EXIF metadata. The AI probability is 78% with 87% confidence.";
  }
  if (q.includes("evidence") || q.includes("score")) {
    return "Key evidence includes diffusion artifacts, GAN texture signatures, and missing camera metadata — combined via ensemble scoring.";
  }
  if (q.includes("metadata")) {
    return "Suspicious metadata: Camera Make, Model, and Date Taken are all missing — typical of AI-generated images.";
  }
  return "This is a sample report demonstrating a likely AI-generated image. Upload your own media at /analyze for a live forensic analysis.";
}
