import "server-only";
import { apiPost } from "@/lib/api/client";
import type { Result } from "@/lib/result.types";
import type { JoinWaitlistInput } from "./waitlist.schemas";
import type { WaitlistFormError } from "./waitlist.types";

// Saving belongs to the API (rules, D1). It answers the same for a new email
// and one already on the list, so the form never reveals who signed up.
export async function addToWaitlist(
  entry: JoinWaitlistInput,
  clientIp: string | undefined,
): Promise<Result<void, WaitlistFormError>> {
  const result = await apiPost(
    "/waitlist",
    {
      name: entry.name,
      email: entry.email,
      business_type: entry.businessType ?? null,
      locale: entry.locale,
      consent: entry.consent,
    },
    { clientIp },
  );

  if (result.ok) return { ok: true, value: undefined };
  if (result.error.code === "RATE_LIMITED") return { ok: false, error: "rateLimited" };
  return { ok: false, error: "unavailable" };
}
