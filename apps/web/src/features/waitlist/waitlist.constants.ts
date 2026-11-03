import type { components } from "@/lib/api/schema";

// Checked against the API's schema: a type the API doesn't accept fails the build.
export const BUSINESS_TYPES = [
  "restaurant",
  "store",
  "services",
  "other",
] as const satisfies readonly components["schemas"]["BusinessType"][];

export const NAME_MAX_LENGTH = 80;
export const EMAIL_MAX_LENGTH = 254;

// Hidden field that people never see; bots fill it in.
export const HONEYPOT_FIELD = "website";
