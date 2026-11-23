import type { VisitorPageState } from "@/components/visitor/visitor.types";
import { LINK_PATH } from "@/lib/site.constants";
import { preferredLocale } from "@/utils/accept-language.utils";

// Where src/proxy.ts serves a public link (plan, 8.2): /c/<address> in the
// browser's language, keeping the address as shared; /<locale>/c/<address>
// as it is. Null for any other page, which Clerk and next-intl handle.
export function linkPagePath(
  pathname: string,
  locales: readonly string[],
  acceptLanguage: string | null,
): string | null {
  const segments = pathname.split("/").slice(1);
  const [first, second, third] = segments;
  const isLink = (segment: string | undefined) => `/${segment}` === LINK_PATH;
  if (segments.length === 2 && isLink(first) && second) {
    return `/${preferredLocale(acceptLanguage, locales, locales[0] ?? "en")}${LINK_PATH}/${second}`;
  }
  if (segments.length === 3 && first && locales.includes(first) && isLink(second) && third) {
    return pathname;
  }
  return null;
}

// What a link's page shows when the API doesn't give it its chat (design 2e).
export function linkPageState(code: string): VisitorPageState {
  if (code === "LINK_NOT_FOUND" || code === "VALIDATION_ERROR") return "notFound";
  if (code === "CHAT_NOT_AVAILABLE") return "unavailable";
  return "loadError";
}
