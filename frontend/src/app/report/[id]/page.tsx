"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import { SiteLayout } from "@/components/layout/site-layout";
import { ReportDashboard } from "@/components/report/report-dashboard";
import {
  getAnalysisReport,
  getAnalysisStatus,
  pollUntilComplete,
} from "@/lib/api";
import type { AnalysisReport } from "@/types/analysis";
import { Loader2, AlertCircle } from "lucide-react";
import { Progress } from "@/components/ui/progress";

export default function ReportPage() {
  const params = useParams();
  const analysisId = params.id as string;
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [statusText, setStatusText] = useState("Loading analysis...");

  const loadReport = useCallback(async () => {
    try {
      const data = await getAnalysisReport(analysisId);
      setReport(data);
      setLoading(false);
      return;
    } catch {
      // Report not ready or not found — check status
    }

    try {
      const status = await getAnalysisStatus(analysisId);

      if (status.status === "failed") {
        setError("Analysis failed. Please try uploading again.");
        setLoading(false);
        return;
      }

      if (status.status !== "completed") {
        setStatusText(
          status.status === "processing"
            ? "Running forensic analysis..."
            : "Queued for analysis..."
        );
        await pollUntilComplete(analysisId, (s) => {
          setStatusText(
            s.status === "processing"
              ? "Running forensic analysis..."
              : "Queued for analysis..."
          );
        });
      }

      const data = await getAnalysisReport(analysisId);
      setReport(data);
      setLoading(false);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load analysis report."
      );
      setLoading(false);
    }
  }, [analysisId]);

  useEffect(() => {
    loadReport();
  }, [loadReport]);

  return (
    <SiteLayout>
      <section className="px-4 py-12 sm:px-6 lg:px-8">
        {loading && (
          <div className="mx-auto flex max-w-md flex-col items-center py-24">
            <Loader2
              className="h-8 w-8 animate-spin text-primary"
              aria-hidden="true"
            />
            <p className="mt-4 text-muted">{statusText}</p>
            <Progress value={66} className="mt-6 w-full" />
          </div>
        )}

        {error && (
          <div className="mx-auto flex max-w-lg items-start gap-3 rounded-xl border border-danger/20 bg-danger/5 p-6 text-danger">
            <AlertCircle className="h-5 w-5 shrink-0" aria-hidden="true" />
            <p>{error}</p>
          </div>
        )}

        {report && <ReportDashboard report={report} />}
      </section>
    </SiteLayout>
  );
}
