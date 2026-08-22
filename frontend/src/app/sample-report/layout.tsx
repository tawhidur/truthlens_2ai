import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Sample Authenticity Report",
  description:
    "See an example TruthLens AI forensic report: verdict, probability scores, per-model ML evidence, metadata findings, and a transparent analysis timeline.",
  path: "/sample-report",
});

export default function SampleReportLayout({ children }: { children: React.ReactNode }) {
  return children;
}
