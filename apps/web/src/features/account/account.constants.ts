import type { Appearance } from "./account.types";

// The longest zone name the API keeps (core/time_zones.py); IANA's are about 30.
export const TIME_ZONE_MAX_LENGTH = 64;

// The regions Account's select groups the zones by, in IANA's own names
// (design 2j). Any other zone, such as UTC, goes under "Other".
export const ZONE_REGIONS = [
  "Africa",
  "America",
  "Antarctica",
  "Arctic",
  "Asia",
  "Atlantic",
  "Australia",
  "Europe",
  "Indian",
  "Pacific",
] as const;

export const OTHER_REGION = "Other";

// The dashboard's looks, in the order Account offers them (design 2j).
export const THEMES = ["light", "dark", "system"] as const;
export const CARD_SHADOWS = ["none", "typical", "optimized"] as const;

// The export's name when the API's header didn't come through.
export const EXPORT_FALLBACK_NAME = "askit.zip";

// How long the downloaded ZIP's address in memory lives: long enough for the
// browser to take the file.
export const FILE_URL_LIFETIME_MS = 60_000;

// The dashboard's look until the account picks one, as the API keeps it
// (migration 0015): light, with no card shadow.
export const DEFAULT_APPEARANCE = { theme: "light", card_shadow: "none" } as const satisfies Appearance;
