import "server-only";
import { z } from "zod";

// Validated once at startup: the app refuses to run with a missing or
// malformed variable. Read env only through this module.
const envSchema = z.object({
  NEXT_PUBLIC_API_URL: z.url(),
  NEXT_PUBLIC_APP_URL: z.url(),
  // Same value as in the API: proves that a server-to-server call (the
  // waitlist) comes from this app. Secret: never give it a NEXT_PUBLIC_ prefix.
  INTERNAL_API_SECRET: z.string().min(32),
  // "waitlist" before launch, "live" once the demo is open.
  LANDING_MODE: z.enum(["waitlist", "live"]).default("waitlist"),
  // Clerk, the dashboard sign-in. Clerk reads both itself; they are checked
  // here so the app refuses to start without them.
  NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY: z.string().regex(/^pk_(test|live)_\S+$/),
  CLERK_SECRET_KEY: z.string().regex(/^sk_(test|live)_\S+$/),
});

export const env = envSchema.parse({
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
  INTERNAL_API_SECRET: process.env.INTERNAL_API_SECRET,
  LANDING_MODE: process.env.LANDING_MODE,
  NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY: process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY,
  CLERK_SECRET_KEY: process.env.CLERK_SECRET_KEY,
});

export type LandingMode = typeof env.LANDING_MODE;
