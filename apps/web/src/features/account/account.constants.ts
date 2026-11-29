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
