"use server";

import { headers } from "next/headers";
import { getClientIp } from "@/utils/client-ip.utils";
import { HONEYPOT_FIELD } from "../waitlist.constants";
import { joinWaitlistSchema } from "../waitlist.schemas";
import { addToWaitlist } from "../waitlist.service";
import type {
  WaitlistField,
  WaitlistFieldError,
  WaitlistFormState,
} from "../waitlist.types";

function text(formData: FormData, key: string): string {
  const value = formData.get(key);
  return typeof value === "string" ? value : "";
}

export async function joinWaitlist(
  _prev: WaitlistFormState,
  formData: FormData,
): Promise<WaitlistFormState> {
  // Bots fill the hidden field: pretend it worked and save nothing.
  if (text(formData, HONEYPOT_FIELD)) return { status: "success" };

  const values = {
    name: text(formData, "name"),
    email: text(formData, "email"),
    businessType: text(formData, "businessType"),
    consent: formData.get("consent") === "on",
  };

  const parsed = joinWaitlistSchema.safeParse({
    ...values,
    businessType: values.businessType || undefined,
    locale: text(formData, "locale"),
  });

  if (!parsed.success) {
    const fieldErrors: Partial<Record<WaitlistField, WaitlistFieldError>> = {};
    for (const issue of parsed.error.issues) {
      const field = issue.path[0];
      if (field === "name" || field === "email" || field === "consent") {
        // The schema only uses keys from WaitlistFieldError as messages.
        fieldErrors[field] ??= issue.message as WaitlistFieldError;
      }
    }
    return { status: "error", fieldErrors, values };
  }

  // The API limits sign-ups per visitor IP; it only sees ours unless we pass it on.
  const result = await addToWaitlist(parsed.data, getClientIp(await headers()));
  if (result.ok) return { status: "success" };
  return { status: "error", fieldErrors: {}, formError: result.error, values };
}
