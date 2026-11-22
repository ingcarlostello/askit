import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type WidgetAndLink = components["schemas"]["WidgetAndLinkOut"];
export type LinkSettings = components["schemas"]["LinkSettingsOut"];
export type WidgetSettings = components["schemas"]["WidgetSettingsOut"];
export type WidgetSettingsInput = components["schemas"]["WidgetSettingsIn"];

// Why the link's address or switch didn't change: a key under
// widgetLink.link.errors.
export type LinkChangeError = "format" | "reserved" | "taken" | "save" | "switch";

// Why a site typed into the card didn't join the list: a key under
// widgetLink.sites.errors.
export type SiteError = "invalid" | "duplicate" | "full";

// Why the widget's settings didn't save: a site the API turned down, by its
// place in the list, or anything else.
export type SettingsSaveError = { reason: "site"; index: number } | { reason: "save" };

// What «Guardar cambios» said (design 2f), in a toast.
export type SettingsNotice = { kind: "saved" } | { kind: "failed" } | { kind: "siteRefused"; site: string };

// The notice above the section's cards (design 2f).
export type WidgetLinkNotice = "noName" | "noDocuments" | "demo";

// The link's QR code (design 2f): its SVG path in modules, its size in
// modules, and a PNG to print.
export type LinkQr = { path: string; size: number; png: string };
