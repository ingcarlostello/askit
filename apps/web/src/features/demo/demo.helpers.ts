import { askErrorKey } from "@/components/chat/chat.helpers";
import type { AskError } from "@/components/chat/chat.types";
import { DEMO_BUSINESS_SLUGS, LOW_QUESTIONS_LEFT } from "./demo.constants";
import type { DemoBusinessSlug, DemoQuota } from "./demo.types";

// The API's error code as a key under demo.errors: the chat's own, plus the
// day's limit and the per-IP backup.
export function demoAskErrorKey(code: string): AskError {
  if (code === "DEMO_LIMIT_REACHED") return "limitReached";
  if (code === "RATE_LIMITED") return "rateLimited";
  return askErrorKey(code);
}

// Whether the web has texts for a business: the URL may name anything.
export function isDemoBusiness(slug: string): slug is DemoBusinessSlug {
  return DEMO_BUSINESS_SLUGS.some((known) => known === slug);
}

// Few enough questions left to warn (design 2c). None left is the limit instead.
export function isLowOnQuestions(left: number): boolean {
  return left > 0 && left <= LOW_QUESTIONS_LEFT;
}

// The day's questions once its reset (00:00 UTC) has passed: all of them, until
// the next one. The next answer brings the API's own count.
export function quotaAfterReset(quota: DemoQuota): DemoQuota {
  const nextReset = new Date(quota.resets_at);
  nextReset.setUTCDate(nextReset.getUTCDate() + 1);
  return {
    ...quota,
    questions_left: quota.questions_per_day,
    resets_at: nextReset.toISOString(),
  };
}
