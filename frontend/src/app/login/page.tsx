import { Suspense } from "react";
import { ShieldCheck } from "lucide-react";
import { SiteLayout } from "@/components/layout/site-layout";
import { authProviders } from "@/auth";
import { LoginButtons } from "@/components/auth/login-buttons";
import { buildMetadata } from "@/lib/seo";

export const metadata = buildMetadata({
  title: "Sign In",
  description: "Sign in with Google or Facebook to analyze media with TruthLens AI.",
  path: "/login",
  noindex: true,
});

export default function LoginPage() {
  return (
    <SiteLayout>
      <section className="relative flex min-h-[80vh] items-center justify-center overflow-hidden px-4 py-16">
        <div className="aurora" aria-hidden="true" />
        <div className="glass gradient-ring relative z-10 w-full max-w-md rounded-3xl p-8 shadow-glow">
          <div className="flex flex-col items-center text-center">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-success text-white shadow-lg">
              <ShieldCheck className="h-7 w-7" aria-hidden="true" />
            </div>
            <h1 className="mt-5 text-2xl font-bold tracking-tight">Sign in to continue</h1>
            <p className="mt-1 text-sm text-muted">
              Create a free account to analyze media and view your reports.
            </p>
          </div>

          <Suspense fallback={<div className="mt-8 h-28 animate-pulse rounded-xl bg-muted-bg/50" />}>
            <LoginButtons providers={authProviders} />
          </Suspense>

          <p className="mt-6 text-center text-xs text-muted">
            By continuing you agree to our{" "}
            <a href="/terms" className="text-primary hover:underline">Terms</a> and{" "}
            <a href="/privacy" className="text-primary hover:underline">Privacy Policy</a>.
          </p>
        </div>
      </section>
    </SiteLayout>
  );
}
