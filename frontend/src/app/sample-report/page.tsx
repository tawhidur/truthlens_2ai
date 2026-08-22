import { SiteLayout } from "@/components/layout/site-layout";
import { ReportDashboard } from "@/components/report/report-dashboard";
import { SAMPLE_REPORT } from "@/lib/sample-data";

export const metadata = {
  title: "Sample Report — TruthLens AI",
};

export default function SampleReportPage() {
  return (
    <SiteLayout>
      <section className="px-4 py-12 sm:px-6 lg:px-8">
        <div className="mx-auto mb-8 max-w-5xl text-center">
          <p className="text-sm font-medium text-primary">Sample Report</p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight">
            Example Authenticity Analysis
          </h1>
          <p className="mt-3 text-muted">
            This is a demonstration report showing how TruthLens AI presents
            findings with full transparency.
          </p>
        </div>
        <ReportDashboard report={SAMPLE_REPORT} isSample />
      </section>
    </SiteLayout>
  );
}
