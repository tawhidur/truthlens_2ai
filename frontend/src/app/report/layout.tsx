import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Analysis Report",
  description: "TruthLens AI forensic authenticity report.",
  path: "/report",
  noindex: true,
});

export default function ReportLayout({ children }: { children: React.ReactNode }) {
  return children;
}
