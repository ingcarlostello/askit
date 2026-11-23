import { withSentryConfig } from "@sentry/nextjs/config";
import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

// On every response (plan, 7n): files keep their declared type, links send
// other sites only the origin, and the camera, microphone and location stay off.
const SECURITY_HEADERS = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

// Only this site may show a page in a frame, so nobody can lay the dashboard
// or the demo under a page of theirs. Not on a widget's window (plan, 8.3):
// src/proxy.ts gives it the frame-ancestors of the site it opened on, and no
// X-Frame-Options, which can't name another site.
const FRAMING_HEADERS = [
  { key: "X-Frame-Options", value: "SAMEORIGIN" },
  { key: "Content-Security-Policy", value: "frame-ancestors 'self'" },
];

// Every path but /<locale>/embed/…, for the languages in src/i18n/routing.ts
// (next.config.test.ts checks each one).
const FRAMED_PATHS = "/((?!(?:en|es)/embed/).*)";

// The widget's loader (plan, 8.3g): every business's site loads it on every
// page, so browsers and the CDN keep it 5 minutes, and a new one reaches every
// site within them.
const WIDGET_SCRIPT_HEADERS = [{ key: "Cache-Control", value: "public, max-age=300" }];

const nextConfig: NextConfig = {
  cacheComponents: true,
  // An address no page answers gets app/global-not-found.tsx, rendered on the
  // server; a catch-all under [locale] only drew its 404 in the browser.
  experimental: { globalNotFound: true },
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
  async headers() {
    return [
      { source: "/:path*", headers: SECURITY_HEADERS },
      { source: FRAMED_PATHS, headers: FRAMING_HEADERS },
      { source: "/widget.js", headers: WIDGET_SCRIPT_HEADERS },
    ];
  },
};

const withNextIntl = createNextIntlPlugin();

// Sentry's build step: with SENTRY_AUTH_TOKEN (Vercel's builds only, never in
// the app), it uploads the source maps so errors show readable code, then
// deletes them from the deploy. Without it, the build only warns. The SDK's
// tracing, debug and Replay code is left out: Askit reports errors only
// (src/lib/monitoring.ts), and every page loaded it (plan, 7n).
export default withSentryConfig(withNextIntl(nextConfig), {
  org: "carlos-a4",
  project: "askit-web",
  authToken: process.env.SENTRY_AUTH_TOKEN,
  silent: !process.env.CI,
  telemetry: false,
  widenClientFileUpload: true,
  sourcemaps: { deleteSourcemapsAfterUpload: true },
  bundleSizeOptimizations: {
    excludeDebugStatements: true,
    excludeTracing: true,
    excludeReplayIframe: true,
    excludeReplayShadowDom: true,
    excludeReplayWorker: true,
  },
});
