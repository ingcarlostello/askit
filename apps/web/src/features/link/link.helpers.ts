import type { AskError } from "@/components/chat/chat.types";
import { LINK_PATH } from "@/lib/site.constants";
import { preferredLocale } from "@/utils/accept-language.utils";
import { VISITOR_COOKIE } from "./link.constants";
import type { LinkAnswer } from "./link.types";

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

// The API's error code as a key under link.errors (8.2f).
export function linkAskErrorKey(code: string): AskError {
  switch (code) {
    case "CHAT_NOT_AVAILABLE":
    case "LINK_NOT_FOUND":
      return "unavailable";
    case "RATE_LIMITED":
      return "rateLimited";
    case "CONVERSATION_NOT_FOUND":
      return "conversationLost";
    default:
      return "failed";
  }
}

// The visitor's cookie (ADR 0008): the API's token until it expires.
// HttpOnly: no script sees it. SameSite=None and Partitioned: the widget's
// frame keeps it too, in the host site's partition (8.3).
export function visitorCookie(answer: Pick<LinkAnswer, "visitor_token" | "visitor_token_expires_at">) {
  return {
    name: VISITOR_COOKIE,
    value: answer.visitor_token,
    expires: new Date(answer.visitor_token_expires_at),
    path: "/",
    secure: true,
    httpOnly: true,
    sameSite: "none",
    partitioned: true,
  } as const;
}
