import { SiteLayout } from "@/components/layout/site-layout";
import { UploadZone } from "@/components/upload/upload-zone";

export const metadata = {
  title: "Analyze Media — TruthLens AI",
};

export default function AnalyzePage() {
  return (
    <SiteLayout>
      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Analyze Your Media
          </h1>
          <p className="mt-4 text-muted">
            Upload an image, audio file, or video to receive a detailed
            authenticity report with forensic evidence.
          </p>
        </div>
        <div className="mt-12">
          <UploadZone />
        </div>
      </section>
    </SiteLayout>
  );
}
