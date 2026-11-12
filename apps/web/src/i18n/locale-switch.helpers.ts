import { routing } from "./routing";

const LOCALES: readonly string[] = routing.locales;
// Only to read a path: it never leaves the function.
const PATH_BASE = "http://path.invalid";

// The query a page keeps when its language changes (plan, 7m): sign-in's
// `redirect_url`, the demo's notice, a filter. A `redirect_url` to a page in
// the old language moves to the new one, so the visitor comes back to where
// they were going, in the language they picked.
export function queryInLocale(
  search: Iterable<[string, string]>,
  locale: string,
): Record<string, string> {
  const query = Object.fromEntries(search);
  if (query.redirect_url) query.redirect_url = urlInLocale(query.redirect_url, locale);
  return query;
}

// A URL, absolute or a path, with its first segment changed to `locale` when
// that segment is a language; any other URL as it came. Clerk only follows a
// redirect_url to an allowed origin, so another site's is left to it.
export function urlInLocale(url: string, locale: string): string {
  const absolute = parseAbsolute(url);
  const isPath = url.startsWith("/") && !url.startsWith("//");
  if (!absolute && !isPath) return url;
  const parsed = absolute ?? new URL(url, PATH_BASE);
  const [, first, ...rest] = parsed.pathname.split("/");
  if (first === undefined || !LOCALES.includes(first)) return url;
  parsed.pathname = ["", locale, ...rest].join("/");
  return absolute ? parsed.href : `${parsed.pathname}${parsed.search}${parsed.hash}`;
}

function parseAbsolute(url: string): URL | null {
  try {
    return new URL(url);
  } catch {
    // Not absolute: a path, or not a URL at all.
    return null;
  }
}
