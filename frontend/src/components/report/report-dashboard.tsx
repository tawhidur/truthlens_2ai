"use client";

import type { AnalysisReport } from "@/types/analysis";
import { motion } from "framer-motion";
import { Download, FileText } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  VerdictCard,
  ScoreGauge,
} from "@/components/report/verdict-card";
import {
  ReportTabs,
  DisclaimerBanner,
  ExplanationCard,
} from "@/components/report/evidence-section";
import { ForensicAssistant } from "@/components/report/forensic-assistant";
import { TransparencyPanel } from "@/components/report/transparency-panel";
import { getPdfDownloadUrl } from "@/lib/api";

interface ReportDashboardProps {
  report: AnalysisReport;
  isSample?: boolean;
}

export function ReportDashboard({ report, isSample = false }: ReportDashboardProps) {
  const handleExportPdf = () => {
    if (isSample) {
      window.print();
      return;
    }
    window.open(getPdfDownloadUrl(report.id), "_blank");
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="mx-auto max-w-5xl space-y-8"
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm text-muted">
            Verification ID: {report.verificationId}
          </p>
          <h1 className="mt-1 text-2xl font-bold">{report.fileName}</h1>
          <p className="mt-1 text-sm text-muted capitalize">
            {report.mediaType} · {new Date(report.createdAt).toLocaleString()}
          </p>
        </div>
        <Button variant="secondary" className="shrink-0" onClick={handleExportPdf}>
          <Download className="h-4 w-4" aria-hidden="true" />
          {isSample ? "Print Report" : "Export PDF"}
        </Button>
      </div>

      {report.previewUrl && report.mediaType === "image" && !isSample && (
        <Card glass className="overflow-hidden">
          <CardContent className="p-4">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={report.previewUrl}
              alt={report.fileName}
              className="mx-auto max-h-80 rounded-xl object-contain"
            />
          </CardContent>
        </Card>
      )}

      <DisclaimerBanner />

      <VerdictCard
        verdict={report.verdict}
        confidence={report.scores.confidence}
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card glass>
          <CardHeader>
            <CardTitle className="text-base">Probability Scores</CardTitle>
          </CardHeader>
          <CardContent className="space-y-5">
            <ScoreGauge
              label="AI Generated Probability"
              value={report.scores.aiProbability}
              color="bg-danger"
            />
            <ScoreGauge
              label="Manipulation Probability"
              value={report.scores.manipulationProbability}
              color="bg-warning"
            />
            <ScoreGauge
              label="Deepfake Probability"
              value={report.scores.deepfakeProbability}
              color="bg-primary"
            />
            <ScoreGauge
              label="Authenticity Score"
              value={report.scores.authenticityScore}
              color="bg-success"
            />
          </CardContent>
        </Card>

        <ExplanationCard explanation={report.explanation} />
      </div>

      {report.details && <TransparencyPanel details={report.details} />}

      <Card glass>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <FileText className="h-5 w-5 text-primary" aria-hidden="true" />
            Forensic Details
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ReportTabs
            evidence={report.evidence}
            metadata={report.metadata}
            timeline={report.timeline}
          />
        </CardContent>
      </Card>

      <ForensicAssistant analysisId={report.id} isSample={isSample} />
    </motion.div>
  );
}
