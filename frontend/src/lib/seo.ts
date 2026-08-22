import type { Metadata } from "next";

export const siteConfig = {
  name: "TruthLens AI",
  shortName: "TruthLens",
  // Configurable at deploy time. Falls back to a placeholder domain.
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "https://truthlens.ai",
  description:
    "TruthLens AI verifies whether images, audio, and video are AI-generated, deepfaked, or authentic — using real neural-network ensembles with transparent, per-model evidence.",
  tagline: "Detect AI-generated media with evidence, not guesswork.",
  keywords: [
    "AI detection",
    "deepfake detection",
    "AI image detector",
    "voice clone detection",
    "media forensics",
    "authenticity verification",
    "synthetic media detection",
    "is this AI generated",
    "deepfake checker",
    "image authenticity",
  ],
  twitter: "@truthlensai",
  locale: "en_US",
};

interface PageMetaOptions {
  title?: string;
  description?: string;
  path?: string;
  noindex?: boolean;
  keywords?: string[];
}

/** Build consistent per-page metadata (canonical, OG, Twitter). */
export function buildMetadata({
  title,
  description,
  path = "/",
  noindex = false,
  keywords,
}: PageMetaOptions = {}): Metadata {
  const url = new URL(path, siteConfig.url).toString();
  const fullTitle = title ? `${title} — ${siteConfig.name}` : `${siteConfig.name} — Multimedia Authenticity Verification`;
  const desc = description ?? siteConfig.description;

  return {
    title: fullTitle,
    description: desc,
    keywords: keywords ?? siteConfig.keywords,
    alternates: { canonical: url },
    robots: noindex
      ? { index: false, follow: false }
      : { index: true, follow: true, googleBot: { index: true, follow: true, "max-image-preview": "large" } },
    openGraph: {
      type: "website",
      url,
      siteName: siteConfig.name,
      title: fullTitle,
      description: desc,
      locale: siteConfig.locale,
    },
    twitter: {
      card: "summary_large_image",
      title: fullTitle,
      description: desc,
      site: siteConfig.twitter,
    },
  };
}
