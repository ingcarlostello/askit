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

// The loader's texts, in the visitor's language (plan, 8.3g): the bubble's
// labels, the window's title, and «No pudimos abrir el chat».
export type BubbleTexts = {
  open: string;
  openUnread: string;
  close: string;
  window: string;
  failedTitle: string;
  failedDetail: string;
  dismiss: string;
  retry: string;
};

// What askit.site/api/widget/<key> answers the loader on a site of the
// business's list: how to draw the bubble, and its texts.
export type BubbleConfig = {
  name: string;
  color: string;
  position: "left" | "right";
  texts: BubbleTexts;
};
