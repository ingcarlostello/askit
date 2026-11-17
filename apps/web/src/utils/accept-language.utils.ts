// The browser's most wanted language among `locales`, from its Accept-Language
// header: by quality, then by order; `fallback` when it wants none of them.
export function preferredLocale(
  acceptLanguage: string | null,
  locales: readonly string[],
  fallback: string,
): string {
  let best: { locale: string; quality: number } | null = null;
  for (const part of (acceptLanguage ?? "").split(",")) {
    const [tag = "", ...params] = part.split(";");
    const locale = tag.trim().split("-")[0]?.toLowerCase() ?? "";
    if (!locales.includes(locale)) continue;
    const q = params.map((param) => param.trim()).find((param) => param.startsWith("q="));
    const quality = q === undefined ? 1 : Number(q.slice(2));
    // q=0 means "not this one"; a malformed q is ignored with it.
    if (!(quality > 0)) continue;
    if (best === null || quality > best.quality) best = { locale, quality };
  }
  return best?.locale ?? fallback;
}
