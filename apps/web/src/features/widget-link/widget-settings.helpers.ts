import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";
import {
  COUNTRY_SECOND_LEVELS,
  DNS_LABEL_PATTERN,
  HOST_MAX_LENGTH,
  LOCAL_HOSTS,
  LOGO_EXTENSIONS,
  LOGO_MAX_BYTES,
  MAX_SITES,
} from "./widget-link.constants";
import type {
  Assistant,
  LogoError,
  LogoSaveError,
  SettingsSaveError,
  SiteError,
  WidgetSettings,
} from "./widget-link.types";

// Kept apart from widget-link.helpers.ts, which draws the QR with node:zlib:
// the widget's form uses these in the browser.

// The origin a site is kept as, from a domain or an address the owner typed:
// "https://<name>", with the path and the rest dropped. The API's rules (plan,
// 8.3a2): a DNS name of two labels or more whose last isn't a number, so an
// IP address never passes. With `allowLocal`, as on a development machine,
// also http://localhost or http://127.0.0.1 with a port. null otherwise.
export function siteOrigin(typed: string, allowLocal: boolean): string | null {
  const text = typed.trim();
  if (text === "" || /\s/.test(text)) return null;
  const hasScheme = text.includes("://");
  const url = parsedUrl(hasScheme ? text : `https://${text}`);
  if (url === null || url.username !== "" || url.password !== "") return null;
  const host = url.hostname.replace(/\.$/, "");
  if (allowLocal && LOCAL_HOSTS.has(host)) {
    const scheme = hasScheme ? url.protocol.slice(0, -1) : "http";
    if (scheme !== "http" && scheme !== "https") return null;
    return `${scheme}://${host}${url.port === "" ? "" : `:${url.port}`}`;
  }
  if (url.protocol !== "https:" || url.port !== "") return null;
  return isDnsName(host) ? `https://${host}` : null;
}

function parsedUrl(text: string): URL | null {
  try {
    return new URL(text);
  } catch {
    // Not an address at all: the site is refused.
    return null;
  }
}

function isDnsName(host: string): boolean {
  const labels = host.split(".");
  return (
    host.length <= HOST_MAX_LENGTH &&
    labels.length >= 2 &&
    labels.every((label) => DNS_LABEL_PATTERN.test(label)) &&
    !/^\d+$/.test(labels.at(-1) ?? "")
  );
}

// A site as the card lists it (design 2f): without "https://", which every
// site but a local one has.
export function shownSite(origin: string): string {
  return origin.replace(/^https:\/\//, "");
}

// The site typed into the card, ready to join the list (design 2f), or why
// not: it isn't a website, it's on the list already, or the list is full.
export function newSite(sites: readonly string[], typed: string, allowLocal: boolean): Result<string, SiteError> {
  const origin = siteOrigin(typed, allowLocal);
  if (origin === null) return { ok: false, error: "invalid" };
  if (sites.includes(origin)) return { ok: false, error: "duplicate" };
  if (sites.length >= MAX_SITES) return { ok: false, error: "full" };
  return { ok: true, value: origin };
}

// The same site with "www.", offered once its domain is added without it
// (design 2f): for laterraza.co or laterraza.com.co, never for a subdomain
// like shop.laterraza.co, a "www." site or a local one.
export function wwwTwin(origin: string): string | null {
  if (!origin.startsWith("https://")) return null;
  const host = shownSite(origin);
  const labels = host.split(".");
  const isCountryDomain =
    labels.length === 3 && labels[2]?.length === 2 && COUNTRY_SECOND_LEVELS.has(labels[1] ?? "");
  const isDomain = labels[0] !== "www" && (labels.length === 2 || isCountryDomain);
  return isDomain ? `https://www.${host}` : null;
}

// Whether the form holds something «Guardar cambios» hasn't saved yet.
export function hasUnsavedChanges(form: WidgetSettings, saved: WidgetSettings): boolean {
  return (
    form.enabled !== saved.enabled ||
    form.color !== saved.color ||
    form.position !== saved.position ||
    form.allowed_origins.length !== saved.allowed_origins.length ||
    form.allowed_origins.some((origin, index) => origin !== saved.allowed_origins[index])
  );
}

// The API's refusal of the widget's settings (plan, 8.3a2): the site it
// turned down, by its place in the list, or a save that failed.
export function settingsSaveError(error: ApiError): SettingsSaveError {
  const index = error.params?.index;
  return error.code === "INVALID_ORIGIN" && typeof index === "number" ? { reason: "site", index } : { reason: "save" };
}

// Whether askit.site itself runs on this machine, as in development: only
// then does the form take local sites, which only a development API accepts.
export function isLocalUrl(url: string): boolean {
  return LOCAL_HOSTS.has(new URL(url).hostname);
}

// What's wrong with a file chosen as the logo, before reading it (design 2f):
// its format, by its extension as the API checks it, or its size. null if
// neither.
export function logoFileError(file: { name: string; size: number }): LogoError | null {
  const name = file.name.toLowerCase();
  if (!LOGO_EXTENSIONS.some((extension) => name.endsWith(extension))) return "format";
  return file.size > LOGO_MAX_BYTES ? "size" : null;
}

// The API's refusal of a logo (plan, 8.3c), as the form says it.
export function logoSaveError(error: ApiError): LogoSaveError {
  if (error.code === "UNSUPPORTED_LOGO_FORMAT") return "format";
  if (error.code === "LOGO_TOO_LARGE") return "size";
  return error.code === "LOGO_UNREADABLE" ? "unreadable" : "save";
}

// The owner's greeting for visitors in `locale` (plan, 5.6): in that
// language, or else in the other one; null when there's none, and Askit's
// greets instead.
export function ownerGreeting(
  assistant: Pick<Assistant, "greeting_en" | "greeting_es">,
  locale: "en" | "es",
): string | null {
  const { greeting_en: english, greeting_es: spanish } = assistant;
  return (locale === "es" ? spanish || english : english || spanish) || null;
}
