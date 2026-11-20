import { preferredLocale } from "@/utils/accept-language.utils";
import { isHexColor } from "@/utils/color.utils";
import { WIDGET_MESSAGE_SOURCE, WINDOW_MESSAGES } from "../widget.constants";
import type { BubbleConfig, BubbleTexts, WindowMessage } from "../widget.types";
import { LOADER_LOCALES, SMALL_SCREEN_MAX_WIDTH } from "./loader.constants";

const TEXT_KEYS = [
  "open",
  "openUnread",
  "close",
  "window",
  "failedTitle",
  "failedDetail",
  "dismiss",
  "retry",
] as const satisfies readonly (keyof BubbleTexts)[];

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

// The window's language (plan, 8.3): the visitor's browser's, in its order of
// preference, as the link reads Accept-Language; English otherwise.
export function loaderLocale(languages: readonly string[]): string {
  return preferredLocale(languages.join(","), LOADER_LOCALES, LOADER_LOCALES[0]);
}

// Where askit.site tells the loader how to draw the bubble, in that language.
export function configUrl(base: string, key: string, locale: string): string {
  return `${base}/api/widget/${encodeURIComponent(key)}?locale=${locale}`;
}

// The window's page, in that language, on the site around it (ADR 0009).
export function windowUrl(base: string, locale: string, key: string, site: string): string {
  return `${base}/${locale}/embed/${encodeURIComponent(key)}?site=${encodeURIComponent(site)}`;
}

// askit.site's answer, if it's what the loader expects; anything else draws
// no bubble.
export function bubbleConfig(data: unknown): BubbleConfig | null {
  if (!isRecord(data) || !isRecord(data.texts)) return null;
  const { name, color, position, texts } = data;
  if (typeof name !== "string" || typeof color !== "string" || !isHexColor(color)) return null;
  if (position !== "left" && position !== "right") return null;
  const entries = TEXT_KEYS.map((key) => [key, texts[key]] as const);
  if (!entries.every(([, text]) => typeof text === "string")) return null;
  // Safe: every key of BubbleTexts was just checked to hold a string.
  return { name, color, position, texts: Object.fromEntries(entries) as BubbleTexts };
}

// A message from the window (plan, 8.3f2), if it's one of the window's.
export function windowMessage(data: unknown): WindowMessage | null {
  if (!isRecord(data) || data.source !== WIDGET_MESSAGE_SOURCE) return null;
  return WINDOW_MESSAGES.find((type) => type === data.type) ?? null;
}

// Whether the window fills the screen, and the bubble hides (design 2f).
export function isSmallScreen(width: number): boolean {
  return width <= SMALL_SCREEN_MAX_WIDTH;
}
