import { canRetry } from "@/components/chat/chat.helpers";
import type { AskError } from "@/components/chat/chat.types";
import type { VisitorPageState } from "@/components/visitor/visitor.types";
import { LINK_PATH } from "@/lib/site.constants";
import { preferredLocale } from "@/utils/accept-language.utils";
import { PHONE_MAX_DIGITS, PHONE_MIN_DIGITS, VISITOR_COOKIE } from "./link.constants";
import type { ContactChannel, LinkAnswer } from "./link.types";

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

// What a link's page shows when the API doesn't give it its chat (design 2e).
export function linkPageState(code: string): VisitorPageState {
  if (code === "LINK_NOT_FOUND" || code === "VALIDATION_ERROR") return "notFound";
  if (code === "CHAT_NOT_AVAILABLE") return "unavailable";
  return "loadError";
}

// Whether trying a link's question again can help: not past the per-IP
// limit, which would fail again until the hour passes (design 2e).
export function linkCanRetry(error: AskError): boolean {
  return canRetry(error) && error !== "rateLimited" && error !== "spamBlocked";
}

// Where the contact button under a "not in the documents" reply goes (plan,
// 8.2f): only wa.me, tel:, mailto: or https, from what the owner wrote. Null
// for anything else: the reply's sentence still shows the channel.
export function contactHref({ kind, value }: ContactChannel): string | null {
  const text = value.trim();
  const digits = text.replace(/\D/g, "");
  const isNumber = digits.length >= PHONE_MIN_DIGITS && digits.length <= PHONE_MAX_DIGITS;
  switch (kind) {
    case "whatsapp":
      return isNumber ? `https://wa.me/${digits}` : null;
    case "phone":
      return isNumber ? `tel:+${digits}` : null;
    case "email":
      return /^[^\s@?&#/:]+@[^\s@?&#/:]+\.[^\s@?&#/:]+$/.test(text) ? `mailto:${text}` : null;
    case "url":
      return URL.canParse(text) && new URL(text).protocol === "https:" ? new URL(text).href : null;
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
