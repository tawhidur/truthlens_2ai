import Link from "next/link";
import { ContentPage } from "@/components/layout/content-page";
import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "About",
  description:
    "TruthLens AI is a transparent multimedia authenticity platform that uses real neural-network ensembles to detect AI-generated and deepfaked images, audio, and video.",
  path: "/about",
});

export default function AboutPage() {
  return (
    <ContentPage
      title="About TruthLens AI"
      subtitle="Transparent, evidence-based detection of AI-generated and manipulated media."
    >
      <p>
        TruthLens AI helps journalists, investigators, moderators, and everyday users answer a
        question that matters more every day: <strong>is this media real?</strong> We analyze
        images, audio, and video with pretrained neural-network detectors and corroborate every
        result with classical forensic signals.
      </p>

      <h2>Why we built it</h2>
      <p>
        Most &ldquo;AI detectors&rdquo; are black boxes that return a single number with no
        explanation. We took the opposite approach: every verdict is backed by per-model scores,
        contributing forensic signals, and a stated confidence basis — so you can audit the
        result rather than simply trust it.
      </p>

      <h2>Our principles</h2>
      <ul>
        <li><strong>Evidence over guesswork.</strong> Real ML models decide the verdict; heuristics corroborate.</li>
        <li><strong>Transparency by default.</strong> We show the how, not just the what.</li>
        <li><strong>Honest about limits.</strong> Detection is probabilistic — we say so on every report.</li>
        <li><strong>Privacy-respecting.</strong> Files are analyzed for your report, not sold or repurposed.</li>
      </ul>

      <h2>Get started</h2>
      <p>
        See the <Link href="/how-it-works">methodology</Link>, review a{" "}
        <Link href="/sample-report">sample report</Link>, or{" "}
        <Link href="/analyze">analyze your own media</Link>.
      </p>
    </ContentPage>
  );
}
