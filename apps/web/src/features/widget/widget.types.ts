import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type WidgetFrame = components["schemas"]["WidgetFrameOut"];
export type WidgetPage = components["schemas"]["WidgetPageOut"];
export type WidgetLocale = components["schemas"]["Locale"];

// A path under /<locale>/embed/: the widget's key, or null when the path
// names none.
export type EmbedPath = { key: string | null };

// What src/proxy.ts answers instead of a widget's window (ADR 0009).
export type EmbedRefusal = 403 | 404 | 503;
