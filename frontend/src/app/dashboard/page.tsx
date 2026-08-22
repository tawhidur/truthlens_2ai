"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  BarChart3,
  Clock,
  FileText,
  Crown,
  ArrowRight,
  Loader2,
  AlertCircle,
} from "lucide-react";
import { SiteLayout } from "@/components/layout/site-layout";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { VERDICT_LABELS, type Verdict } from "@/types/analysis";
import { getDashboardStats, listAnalyses } from "@/lib/api";
import type { AnalysisListItem, DashboardStats } from "@/types/analysis";

const verdictBadgeVariant: Record<
  Verdict,
  "success" | "danger" | "warning" | "secondary"
> = {
  likely_original: "success",
  likely_ai_generated: "danger",
  likely_manipulated: "warning",
  inconclusive: "secondary",
};

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [analyses, setAnalyses] = useState<AnalysisListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([getDashboardStats(), listAnalyses()])
      .then(([statsData, listData]) => {
        setStats(statsData);
        setAnalyses(listData.filter((a) => a.status === "completed"));
      })
      .catch(() =>
        setError(
          "Could not load dashboard data. Make sure the backend is running on port 8000."
        )
      )
      .finally(() => setLoading(false));
  }, []);

  return (
    <SiteLayout>
      <section className="px-4 py-12 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
              <p className="mt-2 text-muted">
                Your recent analyses, usage, and account overview.
              </p>
            </div>
            <Button asChild>
              <Link href="/analyze">
                New Analysis
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
          </div>

          {loading && (
            <div className="mt-16 flex justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-primary" />
            </div>
          )}

          {error && (
            <div className="mt-8 flex items-start gap-3 rounded-xl border border-danger/20 bg-danger/5 p-4 text-sm text-danger">
              <AlertCircle className="h-5 w-5 shrink-0" />
              {error}
            </div>
          )}

          {stats && (
            <>
              <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
                {[
                  {
                    icon: FileText,
                    label: "Total Scans",
                    value: String(stats.totalScans),
                  },
                  {
                    icon: Clock,
                    label: "This Month",
                    value: `${stats.scansThisMonth} / ${stats.scansLimit}`,
                  },
                  {
                    icon: BarChart3,
                    label: "Avg. Confidence",
                    value: `${stats.avgConfidence}%`,
                  },
                  {
                    icon: Crown,
                    label: "Plan",
                    value: stats.plan,
                  },
                ].map((stat, i) => (
                  <motion.div
                    key={stat.label}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.05 }}
                  >
                    <Card glass>
                      <CardContent className="flex items-center gap-4 p-6">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
                          <stat.icon className="h-5 w-5" aria-hidden="true" />
                        </div>
                        <div>
                          <p className="text-sm text-muted">{stat.label}</p>
                          <p className="text-xl font-bold">{stat.value}</p>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                ))}
              </div>

              <Card glass className="mt-10">
                <CardHeader>
                  <CardTitle>Recent Analyses</CardTitle>
                </CardHeader>
                <CardContent>
                  {analyses.length === 0 ? (
                    <div className="py-8 text-center text-muted">
                      <p>No analyses yet.</p>
                      <Button asChild className="mt-4" variant="secondary">
                        <Link href="/analyze">Run your first analysis</Link>
                      </Button>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {analyses.map((analysis) => (
                        <Link
                          key={analysis.id}
                          href={`/report/${analysis.id}`}
                          className="flex items-center justify-between rounded-xl border border-foreground/5 p-4 transition-colors hover:bg-muted-bg/50"
                        >
                          <div>
                            <p className="font-medium">{analysis.fileName}</p>
                            <p className="text-sm text-muted">
                              {new Date(analysis.createdAt).toLocaleDateString()}
                            </p>
                          </div>
                          <div className="flex items-center gap-3">
                            {analysis.confidence != null && (
                              <span className="text-sm text-muted">
                                {Math.round(analysis.confidence)}% confidence
                              </span>
                            )}
                            {analysis.verdict && (
                              <Badge
                                variant={verdictBadgeVariant[analysis.verdict]}
                              >
                                {VERDICT_LABELS[analysis.verdict]}
                              </Badge>
                            )}
                          </div>
                        </Link>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card glass className="mt-6 border-primary/20">
                <CardContent className="flex flex-col items-center p-8 text-center sm:flex-row sm:text-left">
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold">Upgrade to Premium</h3>
                    <p className="mt-2 text-sm text-muted">
                      Unlimited scans, PDF exports, historical reports, and
                      priority analysis.
                    </p>
                  </div>
                  <Button className="mt-4 sm:mt-0" disabled>
                    Coming Soon
                  </Button>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </section>
    </SiteLayout>
  );
}
