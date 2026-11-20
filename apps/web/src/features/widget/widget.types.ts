import type { components } from "@/lib/api/schema";
import type { WINDOW_MESSAGES } from "./widget.constants";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type WidgetFrame = components["schemas"]["WidgetFrameOut"];
export type WidgetPage = components["schemas"]["WidgetPageOut"];
export type WidgetLocale = components["schemas"]["Locale"];

// A path under /<locale>/embed/: the widget's key, or null when the path
// names none.
export type EmbedPath = { key: string | null };

// What src/proxy.ts answers instead of a widget's window (ADR 0009).
export type EmbedRefusal = 403 | 404 | 503;

// A message a widget's window sends its loader (plan, 8.3f2).
export type WindowMessage = (typeof WINDOW_MESSAGES)[number];
