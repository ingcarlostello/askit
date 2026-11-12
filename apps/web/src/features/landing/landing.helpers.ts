import type { LandingMode } from "@/lib/env";
import { DEMO_PATH } from "@/lib/site.constants";
import { SECTION_IDS } from "./landing.constants";

// Where each call to action goes: the waitlist form before launch, the demo
// after, in the page's language ("/es/demo").
export function ctaHref(mode: LandingMode, locale: string): string {
  return mode === "live" ? `/${locale}${DEMO_PATH}` : `#${SECTION_IDS.waitlist}`;
}
