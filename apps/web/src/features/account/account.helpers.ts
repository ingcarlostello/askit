import { OTHER_REGION, ZONE_REGIONS } from "./account.constants";
import type { ZoneGroup, ZoneOption } from "./account.types";

const REGIONS: readonly string[] = ZONE_REGIONS;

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

function regionOf(zone: string): string {
  const [region] = zone.split("/");
  return zone.includes("/") && REGIONS.includes(region) ? region : OTHER_REGION;
}
