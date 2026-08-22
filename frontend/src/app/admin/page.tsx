"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  Users,
  ScanLine,
  DollarSign,
  Activity,
  CheckCircle2,
  XCircle,
  ArrowLeft,
  Loader2,
  LogOut,
  UserCircle,
} from "lucide-react";
import { SiteLayout } from "@/components/layout/site-layout";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { getAdminStats } from "@/lib/api";
import type { AdminStats } from "@/types/analysis";
import { VERDICT_LABELS, type Verdict } from "@/types/analysis";
import { isAuthenticated, clearSession, getAdminEmail } from "@/lib/auth";

export default function AdminPage() {
  const router = useRouter();
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [authed, setAuthed] = useState(false);
  const [email, setEmail] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.replace("/admin/login");
      return;
    }
    setAuthed(true);
    setEmail(getAdminEmail());
    getAdminStats()
      .then(setStats)
      .catch((err) => {
        if (err instanceof Error && err.message === "UNAUTHORIZED") {
          clearSession();
          router.replace("/admin/login");
        }
      })
      .finally(() => setLoading(false));
  }, [router]);

  function handleLogout() {
    clearSession();
    router.replace("/admin/login");
  }

  if (!authed) {
    return (
      <SiteLayout>
        <div className="flex min-h-[60vh] items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      </SiteLayout>
    );
  }

  return (
    <SiteLayout>
      <section className="px-4 py-12 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <Badge variant="secondary" className="mb-2">
                Admin
              </Badge>
              <h1 className="text-3xl font-bold tracking-tight">
                Admin Dashboard
              </h1>
              <p className="mt-2 text-muted">
                Platform analytics, system health, and detection metrics.
              </p>
            </div>
            <div className="flex flex-col items-stretch gap-2 sm:flex-row sm:items-center">
              {email && (
                <span className="inline-flex items-center gap-1.5 rounded-xl bg-muted-bg/60 px-3 py-2 text-sm text-muted">
                  <UserCircle className="h-4 w-4" aria-hidden="true" />
                  {email}
                </span>
              )}
              <Button asChild variant="secondary">
                <Link href="/dashboard">
                  <ArrowLeft className="h-4 w-4" />
                  User Dashboard
                </Link>
              </Button>
              <Button variant="outline" onClick={handleLogout}>
                <LogOut className="h-4 w-4" />
                Sign Out
              </Button>
            </div>
          </div>

          {loading && (
            <div className="mt-16 flex justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-primary" />
            </div>
          )}

          {stats && (
            <>
              <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
                {[
                  { icon: Users, label: "Total Users", value: stats.totalUsers },
                  { icon: ScanLine, label: "Total Scans", value: stats.totalScans },
                  { icon: DollarSign, label: "Revenue", value: `$${stats.revenue}` },
                  {
                    icon: Activity,
                    label: "System Health",
                    value: stats.systemHealth,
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
                          <p className="text-xl font-bold capitalize">
                            {stat.value}
                          </p>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                ))}
              </div>

              <div className="mt-10 grid gap-6 lg:grid-cols-2">
                <Card glass>
                  <CardHeader>
                    <CardTitle>Scan Status</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between rounded-xl bg-muted-bg/50 p-4">
                      <span className="flex items-center gap-2">
                        <CheckCircle2 className="h-5 w-5 text-success" />
                        Completed
                      </span>
                      <span className="text-xl font-bold">
                        {stats.completedScans}
                      </span>
                    </div>
                    <div className="flex items-center justify-between rounded-xl bg-muted-bg/50 p-4">
                      <span className="flex items-center gap-2">
                        <XCircle className="h-5 w-5 text-danger" />
                        Failed
                      </span>
                      <span className="text-xl font-bold">
                        {stats.failedScans}
                      </span>
                    </div>
                  </CardContent>
                </Card>

                <Card glass>
                  <CardHeader>
                    <CardTitle>Verdict Breakdown</CardTitle>
                  </CardHeader>
                  <CardContent>
                    {Object.keys(stats.verdictBreakdown).length === 0 ? (
                      <p className="text-sm text-muted">No completed scans yet.</p>
                    ) : (
                      <div className="space-y-3">
                        {Object.entries(stats.verdictBreakdown).map(
                          ([verdict, count]) => (
                            <div
                              key={verdict}
                              className="flex items-center justify-between rounded-xl border border-foreground/5 p-3"
                            >
                              <span>
                                {VERDICT_LABELS[verdict as Verdict] ?? verdict}
                              </span>
                              <Badge variant="secondary">{count}</Badge>
                            </div>
                          )
                        )}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            </>
          )}
        </div>
      </section>
    </SiteLayout>
  );
}
