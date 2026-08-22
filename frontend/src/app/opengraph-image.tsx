import { ImageResponse } from "next/og";
import { siteConfig } from "@/lib/seo";

export const alt = siteConfig.name;
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OpengraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          padding: "80px",
          background:
            "radial-gradient(ellipse 80% 60% at 30% -10%, #1e3a8a 0%, transparent 55%), radial-gradient(ellipse 70% 60% at 100% 100%, #064e3b 0%, transparent 55%), #030712",
          color: "#f8fafc",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <div
            style={{
              width: 64,
              height: 64,
              borderRadius: 16,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              background: "linear-gradient(135deg, #2563eb, #10b981)",
              fontSize: 34,
            }}
          >
            🛡
          </div>
          <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: -0.5 }}>
            {siteConfig.name}
          </div>
        </div>

        <div
          style={{
            marginTop: 48,
            fontSize: 68,
            fontWeight: 800,
            lineHeight: 1.05,
            maxWidth: 900,
            letterSpacing: -2,
          }}
        >
          Detect AI-generated media with evidence, not guesswork.
        </div>

        <div style={{ marginTop: 32, fontSize: 30, color: "#94a3b8", maxWidth: 880 }}>
          Real neural-network ensembles for images, audio & video — with transparent,
          per-model results.
        </div>
      </div>
    ),
    { ...size }
  );
}
