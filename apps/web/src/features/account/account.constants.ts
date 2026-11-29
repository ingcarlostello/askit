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

// Deleting the account asks for a first factor this recent, as the API does
// (plan, 8.7e1; ADR 0011): Clerk asks the person to verify again otherwise.
export const DELETE_REVERIFICATION = { level: "first_factor", afterMinutes: 10 } as const;

// What the delete dialog lists (design 2j): keys under account.delete.dialog,
// what goes for good and what stays a while.
export const DELETE_GOES = ["documents", "conversations", "assistant", "account"] as const;
export const DELETE_STAYS = ["polar", "backups", "emails", "marks"] as const;

// The plans still charging or able to charge, which deleting cancels at once.
export const PAYING_PLANS: readonly string[] = ["active", "ending", "pastDue"];

// The dashboard's look until the account picks one, as the API keeps it
// (migration 0015): light, with no card shadow.
export const DEFAULT_APPEARANCE = { theme: "light", card_shadow: "none" } as const satisfies Appearance;
