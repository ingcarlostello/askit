import { canRetry, spamPauseEnd } from "@/components/chat/chat.helpers";
import type { AskError, SpamBlocked } from "@/components/chat/chat.types";
import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";
import { PHONE_MAX_DIGITS, PHONE_MIN_DIGITS, VISITOR_COOKIE } from "./visitor.constants";
import type { ContactChannel, VisitorAnswer, VisitorLogo } from "./visitor.types";

// Where askit.site serves a business's logo (plan, 8.3f): at its version, so
// a new logo gets a new address and browsers may keep each one for good.
export function logoPath({ public_key, version }: VisitorLogo): string {
  return `/logos/${encodeURIComponent(public_key)}?v=${encodeURIComponent(version)}`;
}

// The API's error for a visitor's question as a key under link.errors (8.2f),
// on the link and in the widget. Three of them close the chat: it stopped
// answering, or in a widget, its session expired or its site left the list.
export function visitorAskErrorKey(code: string): AskError {
  switch (code) {
    case "CHAT_NOT_AVAILABLE":
    case "LINK_NOT_FOUND":
    case "WIDGET_NOT_FOUND":
      return "unavailable";
    case "EMBED_TOKEN_EXPIRED":
      return "sessionExpired";
    case "SITE_NOT_ALLOWED":
      return "siteNotAllowed";
    case "RATE_LIMITED":
      return "rateLimited";
    case "CONVERSATION_NOT_FOUND":
      return "conversationLost";
    default:
      return "failed";
  }
}

// A visitor's question as its chat takes it: the answer, the spam guard's
// pause until the API's time, or the error's key.
export function visitorAskResult<T>(result: Result<T, ApiError>): Result<T, AskError> | SpamBlocked {
  if (result.ok) return result;
  const pausedUntil = spamPauseEnd(result.error);
  if (pausedUntil !== null) return { ok: false, error: "spamBlocked", pausedUntil };
  return { ok: false, error: visitorAskErrorKey(result.error.code) };
}

// Whether trying a visitor's question again can help: not past the per-IP
// limit, which would fail again until the hour passes (design 2e).
export function visitorCanRetry(error: AskError): boolean {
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

// The visitor's cookie to set after an answer, or null when the question
// already carried the answer's token (plan, 8.3k). Setting a cookie in a
// Server Action makes Next.js render the chat's page again, which asks the
// API for its data once more: if that fails, the visitor loses the
// conversation. So only a new token sets it: a new visitor's, or one whose
// token ran out. The API returns a valid token unchanged.
export function visitorCookieToSet(
  sent: string | null,
  answer: Pick<VisitorAnswer, "visitor_token" | "visitor_token_expires_at">,
) {
  return answer.visitor_token === sent ? null : visitorCookie(answer);
}

// The visitor's cookie (ADR 0008): the API's token until it expires.
// HttpOnly: no script sees it. SameSite=None and Partitioned: the widget's
// frame keeps it too, in the host site's partition (8.3).
export function visitorCookie(answer: Pick<VisitorAnswer, "visitor_token" | "visitor_token_expires_at">) {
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
