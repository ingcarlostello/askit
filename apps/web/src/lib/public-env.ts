// The variables the browser may read (NEXT_PUBLIC_*). Each is read by its full
// name so Next can inline it at build. They're checked with the rest when the
// server starts (src/lib/env.ts), so no schema library reaches the browser:
// every page loads this module, through Sentry (plan, 7n).
export const publicEnv = {
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL ?? "",
  // Sentry's askit-web project, where unexpected errors are reported (rules,
  // 15). A DSN is public by design. Unset or empty, nothing is sent.
  NEXT_PUBLIC_SENTRY_DSN: process.env.NEXT_PUBLIC_SENTRY_DSN || undefined,
  // What Sentry files the errors under: "production" in Vercel's production.
  NEXT_PUBLIC_SENTRY_ENVIRONMENT: process.env.NEXT_PUBLIC_SENTRY_ENVIRONMENT || "development",
} as const;
