import NextAuth from "next-auth";
import Google from "next-auth/providers/google";
import Facebook from "next-auth/providers/facebook";

// Build the provider list from whatever credentials are configured. This lets
// the app run (and the login page render a helpful message) before the OAuth
// apps are set up, instead of crashing.
const googleEnabled = Boolean(process.env.AUTH_GOOGLE_ID && process.env.AUTH_GOOGLE_SECRET);
const facebookEnabled = Boolean(process.env.AUTH_FACEBOOK_ID && process.env.AUTH_FACEBOOK_SECRET);

export const authProviders = {
  google: googleEnabled,
  facebook: facebookEnabled,
  any: googleEnabled || facebookEnabled,
};

const providers = [];
if (googleEnabled) providers.push(Google);
if (facebookEnabled) providers.push(Facebook);

export const { handlers, auth, signIn, signOut } = NextAuth({
  providers,
  trustHost: true,
  session: { strategy: "jwt" },
  pages: {
    signIn: "/login",
    error: "/login",
  },
  callbacks: {
    async jwt({ token, account, profile }) {
      if (account) {
        token.provider = account.provider;
      }
      if (profile?.picture) {
        token.picture = profile.picture as string;
      }
      return token;
    },
    async session({ session, token }) {
      if (session.user) {
        (session.user as { provider?: string }).provider = token.provider as string;
        if (token.picture) session.user.image = token.picture as string;
      }
      return session;
    },
  },
});
