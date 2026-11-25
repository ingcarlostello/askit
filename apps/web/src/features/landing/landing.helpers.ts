import { PRO_PATH } from "@/features/billing/billing.constants";
import type { LandingMode } from "@/lib/env";
import { DEMO_PATH } from "@/lib/site.constants";
import { SECTION_IDS } from "./landing.constants";

// Where each call to action goes: the waitlist form before launch, the demo
// after, in the page's language ("/es/demo"). Once billing opens, the
// pricing's goes to /pro (proHref); the others still lead to the demo.
export function ctaHref(mode: LandingMode, locale: string): string {
  return mode === "waitlist" ? `#${SECTION_IDS.waitlist}` : `/${locale}${DEMO_PATH}`;
}

export function proHref(locale: string): string {
  return `/${locale}${PRO_PATH}`;
}

// The texts of the hero, the header and the closing card: in pro mode they
// stay the live ones (design 2g changes only the pricing and the FAQ).
export type EntryMode = Exclude<LandingMode, "pro">;

export function entryMode(mode: LandingMode): EntryMode {
  return mode === "pro" ? "live" : mode;
}
