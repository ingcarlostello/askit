import { withSentryConfig } from "@sentry/nextjs/config";
import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  // In development Next.js logs every server action with its arguments: the
  // test chat's questions and the waitlist's emails would end up in the
  // terminal, and no log may hold question text or personal data.
  logging: { serverFunctions: false },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

const withNextIntl = createNextIntlPlugin();

// Sentry's build step: with SENTRY_AUTH_TOKEN (Vercel's builds only, never in
// the app), it uploads the source maps so errors show readable code, then
// deletes them from the deploy. Without it, the build only warns.
export default withSentryConfig(withNextIntl(nextConfig), {
  org: "carlos-a4",
  project: "askit-web",
  authToken: process.env.SENTRY_AUTH_TOKEN,
  silent: !process.env.CI,
  telemetry: false,
  widenClientFileUpload: true,
  sourcemaps: { deleteSourcemapsAfterUpload: true },
});
