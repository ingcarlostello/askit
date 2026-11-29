import "server-only";
import { cookies } from "next/headers";
import { isTimeZone } from "@/utils/time-zone.utils";
import { FALLBACK_TIME_ZONE, TIME_ZONE_COOKIE } from "./time-zone.constants";

// The browser's time zone, as TimeZoneSync keeps it in a cookie for the
// dashboard and the demo; null until the browser has told it.
export async function getBrowserTimeZone(): Promise<string | null> {
  const value = (await cookies()).get(TIME_ZONE_COOKIE)?.value;
  return value && isTimeZone(value) ? value : null;
}

// The person's time zone for dates and times (rules, 14): their browser's.
// Dashboard pages use the account's own once it picks one (getOwnerTimeZone,
// plan 8.7b); the demo keeps this one.
export async function getTimeZone(): Promise<string> {
  return (await getBrowserTimeZone()) ?? FALLBACK_TIME_ZONE;
}
