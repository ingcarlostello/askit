import { describe, expect, it } from "vitest";
import {
  contactHref,
  logoPath,
  visitorAskErrorKey,
  visitorAskResult,
  visitorCanRetry,
  visitorCookie,
  visitorCookieToSet,
} from "./visitor.helpers";

describe("logoPath", () => {
  it("names the logo by its widget's key, at its version", () => {
    expect(logoPath({ public_key: "pk_0123456789abcdef0123", version: "9f86d081884c7d65" })).toBe(
      "/logos/pk_0123456789abcdef0123?v=9f86d081884c7d65",
    );
  });

  it("keeps an unexpected value inside its own part of the address", () => {
    expect(logoPath({ public_key: "../x", version: "a&b=c" })).toBe("/logos/..%2Fx?v=a%26b%3Dc");
  });
});

describe("visitorAskErrorKey", () => {
  it.each([
    ["CHAT_NOT_AVAILABLE", "unavailable"],
    // The address or the key stopped answering mid-chat.
    ["LINK_NOT_FOUND", "unavailable"],
    ["WIDGET_NOT_FOUND", "unavailable"],
    // The window's session ran out, or its site left the list (8.3f2).
    ["EMBED_TOKEN_EXPIRED", "sessionExpired"],
    ["SITE_NOT_ALLOWED", "siteNotAllowed"],
    ["RATE_LIMITED", "rateLimited"],
    ["CONVERSATION_NOT_FOUND", "conversationLost"],
    // A visitor has no session: our server's own problem.
    ["UNAUTHORIZED", "failed"],
    ["NETWORK_ERROR", "failed"],
  ])("turns %s into %s", (code, key) => {
    expect(visitorAskErrorKey(code)).toBe(key);
  });
});

describe("visitorAskResult", () => {
  it("passes an answer on", () => {
    expect(visitorAskResult({ ok: true, value: "answer" })).toEqual({ ok: true, value: "answer" });
  });

  it("pauses the chat until the spam guard's time", () => {
    const blocked = { code: "SPAM_BLOCKED", params: { blocked_until: "2026-11-20T21:00:00Z" } };

    expect(visitorAskResult({ ok: false, error: blocked })).toEqual({
      ok: false,
      error: "spamBlocked",
      pausedUntil: "2026-11-20T21:00:00Z",
    });
  });

  it("turns any other error into its key", () => {
    expect(visitorAskResult({ ok: false, error: { code: "EMBED_TOKEN_EXPIRED" } })).toEqual({
      ok: false,
      error: "sessionExpired",
    });
  });
});

describe("visitorCanRetry", () => {
  it.each(["failed", "network", "conversationLost"] as const)("offers to try %s again", (error) => {
    expect(visitorCanRetry(error)).toBe(true);
  });

  // The per-IP limit would fail again until the hour passes (design 2e), and
  // a closed chat asks to come back later or reload the page.
  it.each(["rateLimited", "spamBlocked", "unavailable", "sessionExpired", "siteNotAllowed"] as const)(
    "doesn't when %s",
    (error) => {
      expect(visitorCanRetry(error)).toBe(false);
    },
  );
});

describe("contactHref", () => {
  it.each([
    [{ kind: "whatsapp", value: "+57 300 000 0000" }, "https://wa.me/573000000000"],
    [{ kind: "whatsapp", value: "+1 (415) 555-0100" }, "https://wa.me/14155550100"],
    [{ kind: "phone", value: "+57 601 000 0000" }, "tel:+576010000000"],
    [{ kind: "email", value: "hola@laterraza.example" }, "mailto:hola@laterraza.example"],
    [{ kind: "url", value: "https://laterraza.example/contacto" }, "https://laterraza.example/contacto"],
  ] as const)("opens %o at %s", (contact, href) => {
    expect(contactHref(contact)).toBe(href);
  });

  it.each([
    ["a page without https", { kind: "url", value: "http://laterraza.example" }],
    ["a script", { kind: "url", value: "javascript:alert(1)" }],
    ["an address with a query", { kind: "email", value: "hola@laterraza.example?subject=x" }],
    ["text that isn't an address", { kind: "email", value: "escríbenos" }],
    ["a number too short", { kind: "whatsapp", value: "+57 300" }],
    ["a phone without digits", { kind: "phone", value: "llámanos" }],
  ] as const)("offers no button for %s", (_case, contact) => {
    expect(contactHref(contact)).toBeNull();
  });
});

describe("visitorCookieToSet", () => {
  const answer = {
    visitor_token: "v1.visitor.1763391600.signature",
    visitor_token_expires_at: "2026-11-18T15:00:00Z",
  };

  // Setting it makes Next.js render the chat's page again: if that fails,
  // the visitor loses the conversation (plan, 8.3k).
  it("leaves the cookie alone when the answer brings the token the question carried", () => {
    expect(visitorCookieToSet("v1.visitor.1763391600.signature", answer)).toBeNull();
  });

  it.each([
    ["a new visitor, without a token", null],
    ["a visitor whose token ran out", "v1.visitor.1763300000.signature"],
  ])("sets it for %s", (_case, sent) => {
    expect(visitorCookieToSet(sent, answer)).toEqual(visitorCookie(answer));
  });
});

describe("visitorCookie", () => {
  it("keeps the API's token until it expires, out of scripts' reach, in every frame's partition", () => {
    const cookie = visitorCookie({
      visitor_token: "v1.visitor.1763391600.signature",
      visitor_token_expires_at: "2026-11-18T15:00:00Z",
    });

    expect(cookie).toEqual({
      name: "__Host-askit_vid",
      value: "v1.visitor.1763391600.signature",
      expires: new Date("2026-11-18T15:00:00Z"),
      path: "/",
      secure: true,
      httpOnly: true,
      sameSite: "none",
      partitioned: true,
    });
  });
});
