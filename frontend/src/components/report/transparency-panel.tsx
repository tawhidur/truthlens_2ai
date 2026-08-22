"use client";

import type { AnalysisDetails } from "@/types/analysis";
import { motion } from "framer-motion";
import { Cpu, GitBranch, Microscope, Info } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const targetColor: Record<string, string> = {
  ai: "bg-danger",
  manipulation: "bg-warning",
  deepfake: "bg-primary",
};

function ModelBar({ name, architecture, aiProbability }: { name: string; architecture: string; aiProbability: number }) {
  const ai = Math.round(aiProbability);
  return (
    <div className="rounded-xl border border-foreground/8 bg-muted-bg/40 p-3">
      <div className="flex items-center justify-between gap-2">
        <div className="min-w-0">
          <p className="truncate font-medium" title={name}>
            {name.split("/").pop()}
          </p>
          {architecture && <p className="text-xs text-muted">{architecture}</p>}
        </div>
        <span className="shrink-0 font-mono text-sm font-semibold tabular-nums">{ai}% AI</span>
      </div>
      <div className="mt-2 h-2 overflow-hidden rounded-full bg-foreground/8">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${ai}%` }}
          transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
          className={cn("h-full rounded-full", ai >= 50 ? "bg-danger" : "bg-success")}
        />
      </div>
    </div>
  );
}

export function TransparencyPanel({ details }: { details: AnalysisDetails }) {
  const hasModels = details.models && details.models.length > 0;

  return (
    <Card glass className="gradient-ring">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Microscope className="h-5 w-5 text-primary" aria-hidden="true" />
          How We Analyzed This
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Method */}
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="secondary" className="gap-1.5">
            <GitBranch className="h-3.5 w-3.5" aria-hidden="true" />
            {details.method}
          </Badge>
          {details.primarySignal && (
            <Badge variant="outline">Primary signal: {details.primarySignal}</Badge>
          )}
        </div>

        {/* ML models */}
        {hasModels && (
          <div>
            <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">
              <Cpu className="h-4 w-4 text-primary" aria-hidden="true" />
              ML Model Ensemble
            </h4>
            <div className="grid gap-3 sm:grid-cols-2">
              {details.models.map((m, i) => (
                <ModelBar key={`${m.name}-${i}`} {...m} />
              ))}
            </div>
            {details.models.length > 1 && (
              <p className="mt-2 text-xs text-muted">
                Final score is the average across independent models — diverse architectures
                reduce single-model bias and false positives.
              </p>
            )}
          </div>
        )}

        {/* Signal contributions */}
        {details.signals && details.signals.length > 0 && (
          <div>
            <h4 className="mb-3 text-sm font-semibold">Contributing Signals</h4>
            <div className="space-y-2">
              {details.signals.map((s, i) => (
                <div
                  key={`${s.name}-${i}`}
                  className="flex items-center gap-3 rounded-lg border border-foreground/5 px-3 py-2"
                >
                  <span
                    className={cn("h-2 w-2 shrink-0 rounded-full", targetColor[s.target] ?? "bg-muted")}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1 truncate text-sm" title={s.name}>
                    {s.name}
                  </span>
                  <Badge variant="outline" className="shrink-0 text-[10px] uppercase">
                    {s.target}
                  </Badge>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Confidence basis */}
        {details.confidenceBasis && (
          <div className="rounded-xl bg-muted-bg/40 p-3 text-sm text-muted">
            <span className="font-medium text-foreground">Confidence basis: </span>
            {details.confidenceBasis}
          </div>
        )}

        {/* Notes */}
        {details.notes && (
          <div className="flex gap-2 rounded-xl border border-primary/15 bg-primary/5 p-3 text-xs leading-relaxed text-muted">
            <Info className="h-4 w-4 shrink-0 text-primary" aria-hidden="true" />
            {details.notes}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
