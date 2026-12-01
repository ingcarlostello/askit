import "server-only";
import { z } from "zod";
import { WIDGET_KEY_PATTERN } from "@/features/widget/widget.constants";

// Validated once at startup: the app refuses to run with a missing or
// malformed variable. Read env only through this module.
const envSchema = z.object({
  NEXT_PUBLIC_API_URL: z.url(),
  NEXT_PUBLIC_APP_URL: z.url(),
  // Same value as in the API: proves that a server-to-server call (the
  // waitlist) comes from this app. Secret: never give it a NEXT_PUBLIC_ prefix.
  INTERNAL_API_SECRET: z.string().min(32),
  // "waitlist" before launch, "live" once the demo is open, "pro" once
  // billing opens (plan, 8.4h): the pricing leads to /pro.
  LANDING_MODE: z.enum(["waitlist", "live", "pro"]).default("waitlist"),
  // Askit's own widget on the landing: a business's public key, not a secret.
  // Empty, the landing has no bubble.
  LANDING_WIDGET_KEY: z.preprocess((value) => value || undefined, z.string().regex(WIDGET_KEY_PATTERN).optional()),
  // Clerk, the dashboard sign-in. Clerk reads both itself; they are checked
  // here so the app refuses to start without them.
  NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY: z.string().regex(/^pk_(test|live)_\S+$/),
  CLERK_SECRET_KEY: z.string().regex(/^sk_(test|live)_\S+$/),
  // Read through src/lib/public-env.ts, which the browser loads; checked here.
  NEXT_PUBLIC_SENTRY_DSN: z.preprocess((value) => value || undefined, z.url().optional()),
  NEXT_PUBLIC_SENTRY_ENVIRONMENT: z.string().min(1).default("development"),
});

export const env = envSchema.parse({
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
  INTERNAL_API_SECRET: process.env.INTERNAL_API_SECRET,
  LANDING_MODE: process.env.LANDING_MODE,
  LANDING_WIDGET_KEY: process.env.LANDING_WIDGET_KEY,
  NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY: process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY,
  CLERK_SECRET_KEY: process.env.CLERK_SECRET_KEY,
  NEXT_PUBLIC_SENTRY_DSN: process.env.NEXT_PUBLIC_SENTRY_DSN,
  NEXT_PUBLIC_SENTRY_ENVIRONMENT: process.env.NEXT_PUBLIC_SENTRY_ENVIRONMENT,
});

export type LandingMode = typeof env.LANDING_MODE;
