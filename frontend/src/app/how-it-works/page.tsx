import Link from "next/link";
import { ArrowRight, Cpu, ImageIcon, Music, Video, ShieldCheck, Microscope, Scale } from "lucide-react";
import { SiteLayout } from "@/components/layout/site-layout";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "How It Works",
  description:
    "How TruthLens AI detects AI-generated and deepfaked media: real neural-network ensembles for images, audio, and video, corroborated by forensic heuristics, with fully transparent per-model results.",
  path: "/how-it-works",
});

const pipelines = [
  {
    icon: ImageIcon,
    title: "Images",
    models: "2-model neural ensemble (SwinV2)",
    points: [
      "A benchmarked ensemble averages two independent detectors to reduce single-model bias.",
      "Corroborated by EXIF, Error Level Analysis (ELA), texture-noise, and compression checks.",
      "Genuine camera provenance (make + model + capture date) lowers false positives on real photos.",
    ],
  },
  {
    icon: Music,
    title: "Audio",
    models: "wav2vec2 voice-clone classifier",
    points: [
      "Detects synthetic / cloned speech directly from the waveform.",
      "Decodes WAV, MP3, AAC, and FLAC; resamples to the model's native rate.",
      "Backed by sample-rate, dynamic-range, and channel heuristics.",
    ],
  },
  {
    icon: Video,
    title: "Video",
    models: "Frame sampling + ViT deepfake model",
    points: [
      "Samples frames and scores each for AI generation and face-swap deepfakes.",
      "Aggregates per-frame scores so a few manipulated frames are not washed out.",
      "Audio-only containers are routed to the voice-clone detector.",
    ],
  },
];

const steps = [
  { n: "01", title: "Upload", text: "Your file is uploaded over an encrypted connection and queued for analysis." },
  { n: "02", title: "Extract", text: "Metadata, container structure, and forensic signals are extracted." },
  { n: "03", title: "Detect", text: "Pretrained neural networks produce the authoritative authenticity probability." },
  { n: "04", title: "Corroborate", text: "Forensic heuristics confirm or contextualize the model's verdict." },
  { n: "05", title: "Report", text: "You get a verdict, scores, and a transparent per-model evidence breakdown." },
];

export default function HowItWorksPage() {
  return (
    <SiteLayout>
      <section className="relative overflow-hidden px-4 py-16 sm:px-6 lg:px-8">
        <div className="aurora" aria-hidden="true" />
        <div className="relative z-10 mx-auto max-w-4xl text-center">
          <Badge variant="secondary" className="mb-4">Methodology</Badge>
          <h1 className="text-balance text-4xl font-bold tracking-tight sm:text-5xl">
            How <span className="text-gradient">TruthLens AI</span> works
          </h1>
          <p className="mx-auto mt-5 max-w-2xl text-pretty text-lg text-muted">
            Every verdict combines a real machine-learning model with corroborating forensic
            evidence — and we show you exactly how the score was reached.
          </p>
        </div>
      </section>

      <section className="px-4 pb-8 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-5xl gap-5 sm:grid-cols-2 lg:grid-cols-5">
          {steps.map((s) => (
            <Card key={s.n} glass className="hover-lift">
              <CardContent className="p-5">
                <div className="font-mono text-sm text-primary">{s.n}</div>
                <h3 className="mt-2 font-semibold">{s.title}</h3>
                <p className="mt-1 text-sm text-muted">{s.text}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section className="px-4 py-12 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-5xl">
          <h2 className="flex items-center gap-2 text-2xl font-bold">
            <Cpu className="h-6 w-6 text-primary" aria-hidden="true" /> Detection pipelines
          </h2>
          <div className="mt-6 grid gap-6 lg:grid-cols-3">
            {pipelines.map((p) => (
              <Card key={p.title} glass className="hover-lift h-full gradient-ring">
                <CardContent className="p-6">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-primary/15 to-success/15 text-primary">
                    <p.icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h3 className="mt-4 text-lg font-semibold">{p.title}</h3>
                  <p className="mt-1 text-xs font-medium text-primary">{p.models}</p>
                  <ul className="mt-4 space-y-2 text-sm text-muted">
                    {p.points.map((pt, i) => (
                      <li key={i} className="flex gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-primary/60" aria-hidden="true" />
                        {pt}
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section className="px-4 pb-16 sm:px-6 lg:px-8">
        <div className="mx-auto grid max-w-5xl gap-6 lg:grid-cols-3">
          <Card glass className="lg:col-span-2">
            <CardContent className="p-6">
              <h2 className="flex items-center gap-2 text-xl font-bold">
                <Microscope className="h-5 w-5 text-primary" aria-hidden="true" /> Full transparency
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-muted">
                Each report lists the individual model scores, the forensic signals that
                contributed, the scoring method, and the basis for the confidence value.
                When the model is confident a file is authentic, speculative heuristic flags
                are suppressed so the report never contradicts itself. We believe a detection
                tool should be auditable — not a black box.
              </p>
            </CardContent>
          </Card>
          <Card glass className="border-warning/20 bg-warning/5">
            <CardContent className="p-6">
              <h2 className="flex items-center gap-2 text-lg font-bold">
                <Scale className="h-5 w-5 text-warning" aria-hidden="true" /> Responsible use
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-muted">
                Detection is probabilistic. Heavy compression can lower certainty. Use results
                as supporting evidence, not definitive proof.
              </p>
            </CardContent>
          </Card>
        </div>

        <div className="mx-auto mt-10 max-w-5xl text-center">
          <Button asChild size="lg">
            <Link href="/analyze">
              Try it now <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
        </div>
      </section>
    </SiteLayout>
  );
}
