import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Analyze Media",
  description:
    "Upload an image, audio clip, or video to check if it's AI-generated, deepfaked, or authentic. Get a transparent, evidence-based authenticity report in seconds.",
  path: "/analyze",
  keywords: [
    "check if image is AI",
    "deepfake detector",
    "AI image checker",
    "upload to detect AI",
    "is this photo real",
  ],
});

export default function AnalyzeLayout({ children }: { children: React.ReactNode }) {
  return children;
}
