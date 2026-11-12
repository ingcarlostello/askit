import "server-only";
import { cookies } from "next/headers";
import { isTimeZone } from "@/utils/time-zone.utils";
import { FALLBACK_TIME_ZONE, TIME_ZONE_COOKIE } from "./time-zone.constants";

// The person's time zone for dates and times (rules, 14): their browser's, kept
// in a cookie by the dashboard and the demo, until Account has one (plan, Phase 8).
export async function getTimeZone(): Promise<string> {
  const value = (await cookies()).get(TIME_ZONE_COOKIE)?.value;
  return value && isTimeZone(value) ? value : FALLBACK_TIME_ZONE;
}
