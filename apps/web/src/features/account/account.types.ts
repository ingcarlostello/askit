import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type AccountSettings = components["schemas"]["AccountOut"];
export type PreferencesInput = components["schemas"]["PreferencesIn"];

// A time zone to pick in Account (design 2j): its IANA name, and how it reads.
export type ZoneOption = { value: string; label: string };

// The zones of one region, as the select groups them: `region` is IANA's own
// name for it, or "Other", and names its label under account.zone.regions.
export type ZoneGroup = { region: string; zones: ZoneOption[] };
