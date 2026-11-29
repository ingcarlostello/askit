import "server-only";
import { cache } from "react";
import { apiGet, apiPutAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { getTimeZone } from "@/lib/time-zone";
import { isTimeZone } from "@/utils/time-zone.utils";
import type { AccountSettings, PreferencesInput } from "./account.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The account's own settings (plan, 8.7), read once per request: the
// dashboard's layout follows its language, and its pages its time zone. A
// limited account has them too. The session is checked again here (ADR 0004).
export const getAccount = cache(async (): Promise<Result<AccountSettings, ApiError>> => {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/account", token);
});

// The zone the dashboard writes dates and times in (rules, 14): the one the
// account picked in Account, or else its browser's (plan, 8.7b). The demo
// keeps the browser's.
export async function getOwnerTimeZone(): Promise<string> {
  const account = await getAccount();
  const zone = account.ok ? account.value.time_zone : null;
  return zone !== null && isTimeZone(zone) ? zone : getTimeZone();
}

// Keeps Account's settings, sent whole (design 2j).
export async function savePreferences(input: PreferencesInput): Promise<Result<AccountSettings, "save">> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "save" };
  const result = await apiPutAsOwner("/account/preferences", input, token);
  return result.ok ? result : { ok: false, error: "save" };
}
