import { auth } from "@/auth";
import { AUTH_ENABLED } from "@/lib/auth-config";

// Next 16 renamed `middleware` to `proxy`. Auth.js's `auth()` wrapper augments
// the request with `req.auth` (the session) and works the same way here.
//
// Routes requiring a signed-in user. `/admin` is intentionally excluded — it
// has its own separate JWT auth system.
const PROTECTED = ["/analyze", "/dashboard", "/report"];

export default auth((req) => {
  // Auth feature is currently disabled — see src/lib/auth-config.ts.
  if (!AUTH_ENABLED) return;

  const { nextUrl } = req;
  const isLoggedIn = Boolean(req.auth);

  const needsAuth = PROTECTED.some(
    (p) => nextUrl.pathname === p || nextUrl.pathname.startsWith(`${p}/`)
  );

  if (needsAuth && !isLoggedIn) {
    const loginUrl = new URL("/login", nextUrl.origin);
    loginUrl.searchParams.set("callbackUrl", `${nextUrl.pathname}${nextUrl.search}`);
    return Response.redirect(loginUrl);
  }
});

export const config = {
  matcher: ["/analyze/:path*", "/dashboard/:path*", "/report/:path*"],
};
