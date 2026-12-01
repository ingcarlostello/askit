import type { BillingPlan } from "@/features/billing/billing.types";
import type { ApiError } from "@/lib/api/errors";
import { EXPORT_FALLBACK_NAME, OTHER_REGION, PAYING_PLANS, ZONE_REGIONS } from "./account.constants";
import type { DataExportState, PreferencesInput, ZoneGroup, ZoneOption } from "./account.types";

const REGIONS: readonly string[] = ZONE_REGIONS;

type Theme = PreferencesInput["theme"];
type ShownTheme = Exclude<Theme, "system">;

// The dashboard's theme in effect, which the header's toggle shows (plan,
// v194): the account's, or the operating system's when it follows it.
export function themeInEffect(theme: Theme, prefersDark: boolean): ShownTheme {
  if (theme !== "system") return theme;
  return prefersDark ? "dark" : "light";
}

// What the header's toggle saves: the other one of the theme in effect, as the
// account's own choice. "System" is picked only in Account.
export function nextTheme(theme: Theme, prefersDark: boolean): ShownTheme {
  return themeInEffect(theme, prefersDark) === "dark" ? "light" : "dark";
}

// The zones to pick in Account, grouped by region in IANA's order, each group
// by its labels (design 2j). The saved zone is always among them, even when
// this platform no longer lists it.
export function zoneGroups(zones: readonly string[], saved: string | null, now: Date): ZoneGroup[] {
  const all = saved !== null && !zones.includes(saved) ? [...zones, saved] : zones;
  const byRegion = new Map<string, ZoneOption[]>();
  for (const zone of all) {
    const region = regionOf(zone);
    byRegion.set(region, [...(byRegion.get(region) ?? []), { value: zone, label: zoneLabel(zone, now) }]);
  }
  return [...REGIONS, OTHER_REGION].flatMap((region) => {
    const zonesOfRegion = byRegion.get(region);
    if (zonesOfRegion === undefined) return [];
    return [{ region, zones: zonesOfRegion.sort((a, b) => a.label.localeCompare(b.label, "en")) }];
  });
}

// How a zone reads in the select: its place, without the region the group
// already names, and its offset from UTC at `now`, which daylight saving
// moves ("Argentina / Buenos Aires (GMT-3)").
export function zoneLabel(zone: string, now: Date): string {
  const place = regionOf(zone) === OTHER_REGION ? zone : zone.slice(zone.indexOf("/") + 1);
  return `${place.replaceAll("_", " ").replaceAll("/", " / ")} (${utcOffset(zone, now)})`;
}

// A zone's offset from UTC at `now`, as Intl writes it: "GMT-5", "GMT+5:30",
// "GMT+0".
export function utcOffset(zone: string, now: Date): string {
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: zone, timeZoneName: "shortOffset" }).formatToParts(now);
  return parts.find((part) => part.type === "timeZoneName")?.value ?? "GMT+0";
}

// What a failed export says (design 2j): past the 5 an hour, until when the
// API says to wait from `now`; anything else, a failure to try again.
export function exportFailure(error: ApiError, now: number): DataExportState {
  const wait = error.params?.retry_after_seconds;
  if (error.code !== "RATE_LIMITED" || typeof wait !== "number") return { kind: "failed" };
  return { kind: "rateLimited", until: new Date(now + wait * 1000) };
}

// The ZIP's name from the API's Content-Disposition, in the person's
// language; a plain one if the header didn't come through.
export function exportFileName(disposition: string | null): string {
  const name = disposition?.match(/filename="([^"/\\]+)"/)?.[1];
  return name ?? EXPORT_FALLBACK_NAME;
}

// Whether deleting the account cancels a plan that charges or could charge
// again (design 2j): active, canceled for its period's end, or a failed
// renewal. Not comp, not one that ended, not one Askit couldn't read.
export function isPaying(plan: BillingPlan | null): boolean {
  return plan !== null && PAYING_PLANS.includes(plan.kind);
}

function regionOf(zone: string): string {
  const [region] = zone.split("/");
  return zone.includes("/") && REGIONS.includes(region) ? region : OTHER_REGION;
}
