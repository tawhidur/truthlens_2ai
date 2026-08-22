import { ContentPage } from "@/components/layout/content-page";
import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Terms of Service",
  description: "The terms governing use of TruthLens AI.",
  path: "/terms",
});

export default function TermsPage() {
  return (
    <ContentPage title="Terms of Service" updated="June 15, 2026">
      <p>
        By using TruthLens AI you agree to these terms. This is a general template and should be
        reviewed by counsel before production use.
      </p>

      <h2>Service</h2>
      <p>
        TruthLens AI provides probabilistic analysis of whether media is AI-generated,
        manipulated, or authentic. Results are <strong>supporting evidence, not definitive
        proof</strong>, and must not be the sole basis for consequential decisions.
      </p>

      <h2>Acceptable use</h2>
      <ul>
        <li>Only upload media you have the right to analyze.</li>
        <li>Do not use the service to harass, defame, or unlawfully surveil others.</li>
        <li>Do not attempt to disrupt, reverse-engineer, or overload the service.</li>
      </ul>

      <h2>No warranty</h2>
      <p>
        The service is provided &ldquo;as is&rdquo; without warranties of any kind. Detection
        accuracy varies with content quality, compression, and novel generation techniques.
      </p>

      <h2>Limitation of liability</h2>
      <p>
        To the extent permitted by law, TruthLens AI is not liable for decisions made based on
        its output.
      </p>
    </ContentPage>
  );
}
