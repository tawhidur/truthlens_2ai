"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { signIn } from "next-auth/react";
import { Loader2, AlertTriangle } from "lucide-react";

function GoogleIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" aria-hidden="true">
      <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.27-4.74 3.27-8.1Z" />
      <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.99.66-2.26 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23Z" />
      <path fill="#FBBC05" d="M5.84 14.1a6.6 6.6 0 0 1 0-4.2V7.06H2.18a11 11 0 0 0 0 9.88l3.66-2.84Z" />
      <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1A11 11 0 0 0 2.18 7.06l3.66 2.84C6.71 7.3 9.14 5.38 12 5.38Z" />
    </svg>
  );
}

function FacebookIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" aria-hidden="true">
      <path fill="#1877F2" d="M24 12a12 12 0 1 0-13.88 11.85v-8.38H7.08V12h3.04V9.36c0-3 1.79-4.67 4.53-4.67 1.31 0 2.69.24 2.69.24v2.95h-1.52c-1.49 0-1.96.93-1.96 1.88V12h3.33l-.53 3.47h-2.8v8.38A12 12 0 0 0 24 12Z" />
      <path fill="#fff" d="m16.66 15.47.53-3.47h-3.33v-2.24c0-.95.47-1.88 1.96-1.88h1.52V4.93s-1.38-.24-2.69-.24c-2.74 0-4.53 1.66-4.53 4.67V12H7.08v3.47h3.04v8.38a12.1 12.1 0 0 0 3.74 0v-8.38h2.8Z" />
    </svg>
  );
}

export function LoginButtons({
  providers,
}: {
  providers: { google: boolean; facebook: boolean; any: boolean };
}) {
  const searchParams = useSearchParams();
  const callbackUrl = searchParams.get("callbackUrl") || "/analyze";
  const error = searchParams.get("error");
  const [loading, setLoading] = useState<string | null>(null);

  const handle = (provider: string) => {
    setLoading(provider);
    signIn(provider, { callbackUrl });
  };

  if (!providers.any) {
    return (
      <div className="mt-8 flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4 text-sm text-muted">
        <AlertTriangle className="h-5 w-5 shrink-0 text-warning" aria-hidden="true" />
        <div>
          <p className="font-medium text-foreground">Sign-in is not configured yet</p>
          <p className="mt-1">
            Add Google and/or Facebook OAuth credentials to the environment to enable
            login. See the README for setup steps.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="mt-8 space-y-3">
      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-danger/20 bg-danger/10 px-3 py-2.5 text-sm text-danger">
          <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
          Sign-in failed. Please try again.
        </div>
      )}

      {providers.google && (
        <button
          onClick={() => handle("google")}
          disabled={loading !== null}
          className="flex w-full items-center justify-center gap-3 rounded-xl border border-foreground/10 bg-background/60 py-3 text-sm font-medium transition hover:bg-muted-bg disabled:opacity-60"
        >
          {loading === "google" ? <Loader2 className="h-5 w-5 animate-spin" /> : <GoogleIcon />}
          Continue with Google
        </button>
      )}

      {providers.facebook && (
        <button
          onClick={() => handle("facebook")}
          disabled={loading !== null}
          className="flex w-full items-center justify-center gap-3 rounded-xl border border-foreground/10 bg-background/60 py-3 text-sm font-medium transition hover:bg-muted-bg disabled:opacity-60"
        >
          {loading === "facebook" ? <Loader2 className="h-5 w-5 animate-spin" /> : <FacebookIcon />}
          Continue with Facebook
        </button>
      )}
    </div>
  );
}
