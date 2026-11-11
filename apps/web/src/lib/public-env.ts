import { z } from "zod";

// The variables the browser may read (NEXT_PUBLIC_*), checked like the rest in
// src/lib/env.ts. Each is read by its full name so Next can inline it at build.
export const publicEnv = z
  .object({
    NEXT_PUBLIC_API_URL: z.url(),
    // Sentry's askit-web project, where unexpected errors are reported (rules,
    // 15). A DSN is public by design. Unset or empty, nothing is sent.
    NEXT_PUBLIC_SENTRY_DSN: z.preprocess((value) => value || undefined, z.url().optional()),
    // What Sentry files the errors under: "production" in Vercel's production.
    NEXT_PUBLIC_SENTRY_ENVIRONMENT: z.string().min(1).default("development"),
  })
  .parse({
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
    NEXT_PUBLIC_SENTRY_DSN: process.env.NEXT_PUBLIC_SENTRY_DSN,
    NEXT_PUBLIC_SENTRY_ENVIRONMENT: process.env.NEXT_PUBLIC_SENTRY_ENVIRONMENT,
  });
