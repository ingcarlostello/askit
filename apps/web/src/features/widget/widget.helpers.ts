import type { VisitorPageState } from "@/components/visitor/visitor.types";
import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";
import { EMBED_PATH } from "@/lib/site.constants";
import {
  LOGO_CDN_CACHE,
  LOGO_CONTENT_TYPES,
  LOGO_IMMUTABLE_CACHE,
  SITE_ORIGIN_PATTERN,
  WIDGET_KEY_PATTERN,
} from "./widget.constants";
import type { EmbedPath, EmbedRefusal, WidgetFrame } from "./widget.types";

// Whether src/proxy.ts answers a path as a widget's window (plan, 8.3): any
// path under /<locale>/embed/, with the widget's key when it names one. Null
// for every other page, which Clerk and next-intl handle.
export function embedPath(pathname: string, locales: readonly string[]): EmbedPath | null {
  const [, locale, section, ...rest] = pathname.split("/");
  if (!locale || !locales.includes(locale) || `/${section}` !== EMBED_PATH || rest.length === 0) {
    return null;
  }
  const [key] = rest;
  return { key: rest.length === 1 && key !== undefined && WIDGET_KEY_PATTERN.test(key) ? key : null };
}

// The site a widget's window opens on: the origin its loader (8.3g) puts in
// ?site=. Null for a visit in the address bar (Sec-Fetch-Dest: document),
// which is never a window, and for a value that isn't exactly an origin.
export function embedSite(fetchDest: string | null, site: string | null): string | null {
  if (fetchDest === "document" || site === null || !SITE_ORIGIN_PATTERN.test(site)) return null;
  return URL.canParse(site) && new URL(site).origin === site ? site : null;
}

// What src/proxy.ts answers once the API said where a widget's window may
// show (ADR 0009): null when it may show on `site`. 404 for a key no widget
// has; 403 for a site off the list, and for a widget that doesn't answer,
// whatever the reason, which the API doesn't tell; 503 when the API didn't
// answer in time.
export function embedRefusal(frame: Result<WidgetFrame, ApiError>, site: string): EmbedRefusal | null {
  if (frame.ok) return frame.value.allowed_origins.includes(site) ? null : 403;
  switch (frame.error.code) {
    case "WIDGET_NOT_FOUND":
    case "VALIDATION_ERROR":
      return 404;
    case "CHAT_NOT_AVAILABLE":
      return 403;
    default:
      return 503;
  }
}

// The window's Content-Security-Policy: only the site it opened on, so the
// browser checks that the page around it is that site; 'none' when refused.
export function frameAncestors(site: string | null): string {
  return `frame-ancestors ${site ?? "'none'"}`;
}

// The window's ?site=, as its page reads it: src/proxy.ts refuses a window
// without one, so an empty value only reaches the API to be refused.
export function siteParam(value: string | string[] | undefined): string {
  return typeof value === "string" ? value : "";
}

// The headers askit.site/logos passes on from the API's logo (plan, 8.3f): its
// type, only an image the API keeps, and its caching. At its current version
// Vercel's CDN keeps it a day too (CDN-Cache-Control: max-age alone is only for
// browsers there). Null for anything that isn't a logo.
export function logoHeaders(contentType: string | null, cacheControl: string | null): Headers | null {
  const type = LOGO_CONTENT_TYPES.find((allowed) => allowed === contentType);
  if (type === undefined) return null;
  const isImmutable = cacheControl === LOGO_IMMUTABLE_CACHE;
  const headers = new Headers({ "Content-Type": type, "Cache-Control": isImmutable ? LOGO_IMMUTABLE_CACHE : "no-cache" });
  if (isImmutable) headers.set("CDN-Cache-Control", LOGO_CDN_CACHE);
  return headers;
}

// The status askit.site/logos gives a logo the API didn't send: 404 for an
// unknown key or one without a logo, 429 past the API's per-IP limit, and 503
// when the API didn't answer.
export function logoErrorStatus(code: string): 404 | 429 | 503 {
  if (code === "LOGO_NOT_FOUND" || code === "VALIDATION_ERROR") return 404;
  if (code === "RATE_LIMITED") return 429;
  return 503;
}

// What a widget's window shows when the API doesn't give it its page, with
// the link's states (design 2f). The proxy refused most of these already, so
// they show only when something changed between its check and the page's.
export function widgetPageState(code: string): VisitorPageState {
  if (code === "WIDGET_NOT_FOUND" || code === "VALIDATION_ERROR") return "notFound";
  if (code === "CHAT_NOT_AVAILABLE" || code === "SITE_NOT_ALLOWED") return "unavailable";
  return "loadError";
}
