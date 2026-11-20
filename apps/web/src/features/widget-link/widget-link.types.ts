import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type WidgetAndLink = components["schemas"]["WidgetAndLinkOut"];
export type LinkSettings = components["schemas"]["LinkSettingsOut"];

// Why the link's address or switch didn't change: a key under
// widgetLink.link.errors.
export type LinkChangeError = "format" | "reserved" | "taken" | "save" | "switch";

// The notice above the section's cards (design 2f).
export type WidgetLinkNotice = "noName" | "noDocuments" | "demo";

// The link's QR code (design 2f): its SVG path in modules, its size in
// modules, and a PNG to print.
export type LinkQr = { path: string; size: number; png: string };
