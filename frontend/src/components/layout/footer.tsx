import Link from "next/link";
import { ScanEye } from "lucide-react";

const productLinks = [
  { href: "/analyze", label: "Analyze Media" },
  { href: "/how-it-works", label: "How It Works" },
  { href: "/sample-report", label: "Sample Report" },
  { href: "/dashboard", label: "Dashboard" },
];

const companyLinks = [
  { href: "/about", label: "About" },
  { href: "/privacy", label: "Privacy Policy" },
  { href: "/terms", label: "Terms of Service" },
];

export function Footer() {
  return (
    <footer className="border-t border-foreground/5 bg-muted-bg/30">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-4">
          <div className="md:col-span-2">
            <Link href="/" className="flex w-fit items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-primary to-success text-white">
                <ScanEye className="h-4 w-4" aria-hidden="true" />
              </div>
              <span className="font-semibold">TruthLens AI</span>
            </Link>
            <p className="mt-4 max-w-md text-sm text-muted">
              Multimedia authenticity verification powered by real neural-network
              ensembles. Evidence-based scoring with full transparency.
            </p>
          </div>

          <div>
            <h4 className="text-sm font-semibold">Product</h4>
            <ul className="mt-4 space-y-2 text-sm text-muted">
              {productLinks.map((l) => (
                <li key={l.href}>
                  <Link href={l.href} className="transition-colors hover:text-foreground">
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-semibold">Company &amp; Legal</h4>
            <ul className="mt-4 space-y-2 text-sm text-muted">
              {companyLinks.map((l) => (
                <li key={l.href}>
                  <Link href={l.href} className="transition-colors hover:text-foreground">
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="mt-12 border-t border-foreground/5 pt-8">
          <p className="text-xs leading-relaxed text-muted">
            AI-generated content detection is probabilistic. Results are based on
            forensic indicators and machine learning models and should be used as
            supporting evidence rather than definitive proof.
          </p>
          <p className="mt-4 text-xs text-muted">
            © {new Date().getFullYear()} TruthLens AI. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
}
