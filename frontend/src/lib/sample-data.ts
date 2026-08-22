import type { AnalysisReport } from "@/types/analysis";

export const SAMPLE_REPORT: AnalysisReport = {
  id: "sample-001",
  verificationId: "TL-2026-4F8A2B9C",
  fileName: "portrait_sample.jpg",
  mediaType: "image",
  verdict: "likely_ai_generated",
  scores: {
    authenticityScore: 22,
    aiProbability: 78,
    manipulationProbability: 45,
    deepfakeProbability: 12,
    confidence: 87,
  },
  explanation:
    "Several visual patterns commonly associated with diffusion-based image generation were identified. Metadata normally produced by smartphone cameras was absent. Texture consistency in hair and skin regions showed synthetic signatures typical of generative models.",
  evidence: [
    {
      id: "e1",
      title: "Diffusion artifacts detected",
      description:
        "High-frequency noise patterns consistent with latent diffusion model output were found in background regions.",
      severity: "critical",
      category: "AI Generation",
    },
    {
      id: "e2",
      title: "GAN texture signatures identified",
      description:
        "Repeating micro-textures in fabric and foliage suggest generative synthesis rather than photographic capture.",
      severity: "warning",
      category: "AI Generation",
    },
    {
      id: "e3",
      title: "Metadata missing",
      description:
        "Expected EXIF fields (camera make, model, GPS, lens info) were absent from the file.",
      severity: "warning",
      category: "Metadata",
    },
    {
      id: "e4",
      title: "Compression anomalies detected",
      description:
        "Non-standard compression artifacts suggest the image may have been re-encoded after generation.",
      severity: "info",
      category: "Forensics",
    },
  ],
  metadata: [
    { key: "Camera Make", value: "Not found", status: "missing" },
    { key: "Camera Model", value: "Not found", status: "missing" },
    { key: "Date Taken", value: "Not found", status: "missing" },
    { key: "Software", value: "Unknown", status: "suspicious" },
    { key: "Dimensions", value: "1024 × 1024", status: "normal" },
    { key: "Color Space", value: "sRGB", status: "normal" },
  ],
  timeline: [
    {
      id: "t1",
      stage: "Upload received",
      timestamp: "2026-06-15T10:00:00Z",
      status: "completed",
    },
    {
      id: "t2",
      stage: "Metadata extraction",
      timestamp: "2026-06-15T10:00:02Z",
      status: "completed",
    },
    {
      id: "t3",
      stage: "Forensic analysis",
      timestamp: "2026-06-15T10:00:08Z",
      status: "completed",
    },
    {
      id: "t4",
      stage: "AI detection ensemble",
      timestamp: "2026-06-15T10:00:15Z",
      status: "completed",
    },
    {
      id: "t5",
      stage: "Final verdict",
      timestamp: "2026-06-15T10:00:18Z",
      status: "completed",
    },
  ],
  createdAt: "2026-06-15T10:00:18Z",
  details: {
    method: "ML model(s) + forensic heuristics",
    primarySignal: "AI detection ensemble: 78% likely AI-generated",
    models: [
      { name: "haywoodsloan/ai-image-detector-deploy", architecture: "SwinV2", aiProbability: 71, label: "" },
      { name: "Organika/sdxl-detector", architecture: "SwinV2", aiProbability: 85, label: "" },
    ],
    signals: [
      { name: "AI detection ensemble: 78% likely AI-generated", category: "AI Generation", value: "Average across two neural detectors", impact: 4, target: "ai" },
      { name: "Diffusion model artifacts", category: "AI Generation", value: "Frequency-domain artifacts", impact: 3, target: "ai" },
      { name: "Metadata missing", category: "Metadata", value: "No camera EXIF", impact: 2, target: "ai" },
      { name: "Heavy compression detected", category: "Forensics", value: "Low bytes-per-pixel", impact: 1, target: "manipulation" },
    ],
    confidenceBasis:
      "Confidence (87%) is weighted by the number and severity of corroborating signals (5 items). An ML ensemble produced the authoritative probability; heuristics corroborate it.",
    notes:
      "AI/deepfake detection is probabilistic. Heavy compression (messaging apps, re-encoding) reduces model certainty and may yield inconclusive results.",
  },
};
