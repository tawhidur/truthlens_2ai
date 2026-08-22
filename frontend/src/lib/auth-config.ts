// ── Auth feature flag ───────────────────────────────────────────────────────
// The Google/Facebook login gate is temporarily DISABLED.
// All login code (Auth.js config, /login page, proxy gate, header session UI)
// remains in place — flip this to `true` to re-enable the feature later.
//
// When re-enabling, make sure the OAuth env vars are set (see README):
//   AUTH_SECRET, AUTH_GOOGLE_ID/SECRET, AUTH_FACEBOOK_ID/SECRET
export const AUTH_ENABLED = false;
