import { z } from "zod";

// The variables the browser may read (NEXT_PUBLIC_*), checked like the rest in
// src/lib/env.ts. Each is read by its full name so Next can inline it at build.
export const publicEnv = z
  .object({ NEXT_PUBLIC_API_URL: z.url() })
  .parse({ NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL });
