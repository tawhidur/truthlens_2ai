"use client";

import type { Verdict } from "@/types/analysis";
import { VERDICT_LABELS } from "@/types/analysis";
import { Badge } from "@/components/ui/badge";
import { cn, formatPercent } from "@/lib/utils";
import {
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  XCircle,
} from "lucide-react";

const verdictConfig: Record<
  Verdict,
  {
    variant: "success" | "warning" | "danger" | "secondary";
    icon: typeof CheckCircle2;
    color: string;
  }
> = {
  likely_original: {
    variant: "success",
    icon: CheckCircle2,
    color: "text-success",
  },
  likely_ai_generated: {
    variant: "danger",
    icon: XCircle,
    color: "text-danger",
  },
  likely_manipulated: {
    variant: "warning",
    icon: AlertTriangle,
    color: "text-warning",
  },
  inconclusive: {
    variant: "secondary",
    icon: HelpCircle,
    color: "text-muted",
  },
};

interface VerdictCardProps {
  verdict: Verdict;
  confidence: number;
  className?: string;
}

export function VerdictCard({ verdict, confidence, className }: VerdictCardProps) {
  const config = verdictConfig[verdict];
  const Icon = config.icon;

  return (
    <div
      className={cn(
        "glass rounded-2xl border p-6 sm:p-8",
        className
      )}
    >
      <div className="flex items-start gap-4">
        <div
          className={cn(
            "flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-current/10",
            config.color
          )}
        >
          <Icon className="h-6 w-6" aria-hidden="true" />
        </div>
        <div>
          <p className="text-sm font-medium text-muted">Overall Verdict</p>
          <h2 className="mt-1 text-2xl font-bold sm:text-3xl">
            {VERDICT_LABELS[verdict]}
          </h2>
          <Badge variant={config.variant} className="mt-3">
            {formatPercent(confidence)} confidence
          </Badge>
        </div>
      </div>
    </div>
  );
}

interface ScoreGaugeProps {
  label: string;
  value: number;
  color?: string;
}

export function ScoreGauge({
  label,
  value,
  color = "bg-primary",
}: ScoreGaugeProps) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm">
        <span className="text-muted">{label}</span>
        <span className="font-semibold">{formatPercent(value)}</span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-muted-bg">
        <div
          className={cn("h-full rounded-full transition-all duration-700", color)}
          style={{ width: `${value}%` }}
          role="progressbar"
          aria-valuenow={value}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={label}
        />
      </div>
    </div>
  );
}
