"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  Shield,
  FileSearch,
  Brain,
  Lock,
  ArrowRight,
  Sparkles,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

const features = [
  {
    icon: Brain,
    title: "Real Neural Ensembles",
    description:
      "Authenticity is decided by pretrained deep-learning models — an image ensemble, a wav2vec2 voice-clone detector, and frame-level deepfake analysis — not by guesswork.",
  },
  {
    icon: FileSearch,
    title: "Full Transparency",
    description:
      "Every report shows the per-model scores, contributing signals, and confidence basis. You see exactly how the verdict was reached.",
  },
  {
    icon: Shield,
    title: "Multi-Modal Coverage",
    description:
      "Images, audio, and video each get a dedicated ML pipeline plus corroborating forensic heuristics (EXIF, ELA, bitrate, spectral).",
  },
  {
    icon: Lock,
    title: "Secured Admin Portal",
    description:
      "JWT-authenticated admin analytics, signed media URLs, and a probabilistic disclaimer on every report for responsible use.",
  },
];

const stats = [
  { value: "3", label: "ML detection models" },
  { value: "3", label: "Media formats" },
  { value: "Per-model", label: "Score transparency" },
  { value: "<30s", label: "Analysis time" },
];

export function HeroSection() {
  return (
    <section className="relative overflow-hidden px-4 pb-20 pt-16 sm:px-6 lg:px-8">
      <div className="aurora" aria-hidden="true" />
      <div className="relative z-10 mx-auto max-w-7xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="mx-auto max-w-3xl text-center"
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.1 }}
            className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/5 px-4 py-1.5 text-sm text-primary backdrop-blur"
          >
            <Sparkles className="h-4 w-4 animate-pulse" aria-hidden="true" />
            Real ML detection for multimedia authenticity
          </motion.div>

          <h1 className="text-balance text-4xl font-bold tracking-tight sm:text-5xl lg:text-6xl">
            Detect AI-Generated Media with{" "}
            <span className="text-gradient">Evidence, Not Guesswork</span>
          </h1>

          <p className="mx-auto mt-6 max-w-2xl text-pretty text-lg leading-relaxed text-muted sm:text-xl">
            Upload images, audio, or video and receive a transparent authenticity
            analysis powered by real neural-network ensembles — with per-model scores
            you can verify.
          </p>

          <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
            <Button asChild size="lg">
              <Link href="/analyze">
                Start Analysis
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button asChild variant="secondary" size="lg">
              <Link href="/sample-report">View Sample Report</Link>
            </Button>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mx-auto mt-16 grid max-w-4xl grid-cols-2 gap-4 sm:grid-cols-4"
        >
          {stats.map((stat) => (
            <div
              key={stat.label}
              className="glass hover-lift rounded-2xl p-4 text-center"
            >
              <div className="text-2xl font-bold text-gradient">{stat.value}</div>
              <div className="mt-1 text-xs text-muted">{stat.label}</div>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}

export function FeaturesSection() {
  return (
    <section id="features" className="px-4 py-20 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Built for trust and transparency
          </h2>
          <p className="mt-4 text-muted">
            Every analysis combines multiple forensic signals with explainable
            AI — so you understand the why, not just the verdict.
          </p>
        </div>

        <div className="mt-16 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.1 }}
            >
              <Card glass className="hover-lift h-full hover:shadow-glow">
                <CardContent className="p-6">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-primary/15 to-success/15 text-primary">
                    <feature.icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h3 className="mt-4 font-semibold">{feature.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted">
                    {feature.description}
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function CtaSection() {
  return (
    <section className="px-4 py-20 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl">
        <Card glass className="overflow-hidden">
          <CardContent className="p-8 text-center sm:p-12">
            <h2 className="text-2xl font-bold sm:text-3xl">
              Ready to verify your media?
            </h2>
            <p className="mx-auto mt-4 max-w-lg text-muted">
              Start with a free analysis. No account required for your first scan.
            </p>
            <Button asChild size="lg" className="mt-8">
              <Link href="/analyze">
                Upload & Analyze
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    </section>
  );
}
