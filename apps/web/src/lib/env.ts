import "server-only";
import { z } from "zod";

// Validated once at startup: the app refuses to run with a missing or
// malformed variable. Read env only through this module.
const envSchema = z.object({
  NEXT_PUBLIC_API_URL: z.url(),
  NEXT_PUBLIC_APP_URL: z.url(),
  // "waitlist" before launch, "live" once the demo is open.
  LANDING_MODE: z.enum(["waitlist", "live"]).default("waitlist"),
});

export const env = envSchema.parse({
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
  LANDING_MODE: process.env.LANDING_MODE,
});

export type LandingMode = typeof env.LANDING_MODE;
