"use client";

import type { EvidenceItem, MetadataFinding, TimelineEvent } from "@/types/analysis";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  AlertCircle,
  AlertTriangle,
  Info,
  CheckCircle2,
  Clock,
} from "lucide-react";
import { cn } from "@/lib/utils";

const severityConfig = {
  critical: { icon: AlertCircle, variant: "danger" as const },
  high: { icon: AlertCircle, variant: "danger" as const },
  warning: { icon: AlertTriangle, variant: "warning" as const },
  info: { icon: Info, variant: "secondary" as const },
};

const statusConfig = {
  normal: { icon: CheckCircle2, className: "text-success" },
  suspicious: { icon: AlertTriangle, className: "text-warning" },
  missing: { icon: AlertCircle, className: "text-danger" },
};

export function EvidenceList({ evidence }: { evidence: EvidenceItem[] }) {
  return (
    <div className="space-y-3">
      {evidence.map((item) => {
        const config = severityConfig[item.severity];
        const Icon = config.icon;
        return (
          <Card key={item.id} className="overflow-hidden">
            <CardContent className="flex gap-4 p-4">
              <div className="mt-0.5 shrink-0">
                <Icon
                  className={cn(
                    "h-5 w-5",
                    (item.severity === "critical" || item.severity === "high") && "text-danger",
                    item.severity === "warning" && "text-warning",
                    item.severity === "info" && "text-muted"
                  )}
                  aria-hidden="true"
                />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h4 className="font-medium">{item.title}</h4>
                  <Badge variant={config.variant}>{item.category}</Badge>
                </div>
                <p className="mt-1 text-sm text-muted">{item.description}</p>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}

export function MetadataTable({ metadata }: { metadata: MetadataFinding[] }) {
  return (
    <div className="overflow-hidden rounded-xl border border-foreground/8">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-foreground/8 bg-muted-bg/50">
            <th className="px-4 py-3 text-left font-medium">Field</th>
            <th className="px-4 py-3 text-left font-medium">Value</th>
            <th className="px-4 py-3 text-left font-medium">Status</th>
          </tr>
        </thead>
        <tbody>
          {metadata.map((row) => {
            const config = statusConfig[row.status];
            const Icon = config.icon;
            return (
              <tr
                key={row.key}
                className="border-b border-foreground/5 last:border-0"
              >
                <td className="px-4 py-3 font-medium">{row.key}</td>
                <td className="px-4 py-3 text-muted">{row.value}</td>
                <td className="px-4 py-3">
                  <span className={cn("inline-flex items-center gap-1.5", config.className)}>
                    <Icon className="h-4 w-4" aria-hidden="true" />
                    <span className="capitalize">{row.status}</span>
                  </span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export function ForensicTimeline({ timeline }: { timeline: TimelineEvent[] }) {
  return (
    <div className="relative space-y-0">
      {timeline.map((event, i) => (
        <div key={event.id} className="relative flex gap-4 pb-8 last:pb-0">
          {i < timeline.length - 1 && (
            <div className="absolute left-[11px] top-6 h-full w-px bg-foreground/10" />
          )}
          <div
            className={cn(
              "relative z-10 mt-1 flex h-6 w-6 shrink-0 items-center justify-center rounded-full",
              event.status === "completed" && "bg-success/20 text-success",
              event.status === "running" && "bg-primary/20 text-primary",
              event.status === "pending" && "bg-muted-bg text-muted"
            )}
          >
            {event.status === "completed" ? (
              <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Clock className="h-3.5 w-3.5" aria-hidden="true" />
            )}
          </div>
          <div>
            <p className="font-medium">{event.stage}</p>
            <p className="text-xs text-muted">
              {new Date(event.timestamp).toLocaleString()}
            </p>
          </div>
        </div>
      ))}
    </div>
  );
}

export function ReportTabs({
  evidence,
  metadata,
  timeline,
}: {
  evidence: EvidenceItem[];
  metadata: MetadataFinding[];
  timeline: TimelineEvent[];
}) {
  return (
    <Tabs defaultValue="evidence" className="w-full">
      <TabsList className="w-full justify-start">
        <TabsTrigger value="evidence">Evidence</TabsTrigger>
        <TabsTrigger value="metadata">Metadata</TabsTrigger>
        <TabsTrigger value="timeline">Timeline</TabsTrigger>
      </TabsList>
      <TabsContent value="evidence">
        <EvidenceList evidence={evidence} />
      </TabsContent>
      <TabsContent value="metadata">
        <MetadataTable metadata={metadata} />
      </TabsContent>
      <TabsContent value="timeline">
        <ForensicTimeline timeline={timeline} />
      </TabsContent>
    </Tabs>
  );
}

export function DisclaimerBanner() {
  return (
    <Card className="border-warning/20 bg-warning/5">
      <CardContent className="p-4 text-sm leading-relaxed text-muted">
        <strong className="text-foreground">Important:</strong> AI-generated
        content detection is probabilistic. Results are based on forensic
        indicators and machine learning models and should be used as supporting
        evidence rather than definitive proof.
      </CardContent>
    </Card>
  );
}

export function ExplanationCard({ explanation }: { explanation: string }) {
  return (
    <Card glass>
      <CardHeader>
        <CardTitle className="text-base">Explainability</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm leading-relaxed text-muted">{explanation}</p>
      </CardContent>
    </Card>
  );
}
