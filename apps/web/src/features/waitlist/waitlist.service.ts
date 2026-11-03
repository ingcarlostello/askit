import "server-only";
import { apiPost } from "@/lib/api/client";
import type { Result } from "@/lib/result.types";
import type { JoinWaitlistInput } from "./waitlist.schemas";
import type { WaitlistFormError } from "./waitlist.types";

// Saving and the confirmation email belong to the API (rules, D1).
export async function addToWaitlist(
  entry: JoinWaitlistInput,
): Promise<Result<void, WaitlistFormError>> {
  const result = await apiPost("/waitlist", {
    name: entry.name,
    email: entry.email,
    business_type: entry.businessType ?? null,
    locale: entry.locale,
    consent: entry.consent,
  });

  if (result.ok) return { ok: true, value: undefined };
  // An email that is already on the list gets the same answer as a new one,
  // so the form never reveals who signed up.
  if (result.error.code === "WAITLIST_DUPLICATE") return { ok: true, value: undefined };
  if (result.error.code === "RATE_LIMITED") return { ok: false, error: "rateLimited" };
  return { ok: false, error: "unavailable" };
}
