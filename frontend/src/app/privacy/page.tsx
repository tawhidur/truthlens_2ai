import { ContentPage } from "@/components/layout/content-page";
import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Privacy Policy",
  description: "How TruthLens AI handles uploaded media and personal data.",
  path: "/privacy",
});

export default function PrivacyPage() {
  return (
    <ContentPage title="Privacy Policy" updated="June 15, 2026">
      <p>
        This policy explains what data TruthLens AI processes and how. It is provided as a
        general template and should be reviewed by counsel before production use.
      </p>

      <h2>What we process</h2>
      <ul>
        <li><strong>Uploaded media</strong> — the files you submit, used solely to generate your analysis report.</li>
        <li><strong>Analysis results</strong> — verdicts, scores, and extracted metadata stored with your report.</li>
        <li><strong>Operational data</strong> — basic, non-identifying usage needed to run the service.</li>
      </ul>

      <h2>How we use it</h2>
      <p>
        Uploaded media is used only to produce your authenticity report. We do not sell your
        media or use it to train third-party models. Reports are retained so you can revisit
        them and may be deleted on request.
      </p>

      <h2>Security</h2>
      <p>
        Media is transferred over encrypted connections and access to stored files is served via
        application-controlled endpoints. No security measure is perfect; use discretion with
        sensitive content.
      </p>

      <h2>Your choices</h2>
      <p>
        You may request deletion of your analyses. For data requests, contact the operator of
        this deployment.
      </p>
    </ContentPage>
  );
}
