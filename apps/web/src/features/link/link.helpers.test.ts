import { describe, expect, it } from "vitest";
import {
  contactHref,
  linkAskErrorKey,
  linkCanRetry,
  linkPagePath,
  linkPageState,
  visitorCookie,
} from "./link.helpers";

const LOCALES = ["en", "es"] as const;

describe("linkPagePath", () => {
  it("serves a shared address in the browser's language", () => {
    expect(linkPagePath("/c/la-esquina", LOCALES, "es-CO,es;q=0.9")).toBe("/es/c/la-esquina");
    expect(linkPagePath("/c/la-esquina", LOCALES, "en-US")).toBe("/en/c/la-esquina");
    expect(linkPagePath("/c/la-esquina", LOCALES, null)).toBe("/en/c/la-esquina");
  });

  it("keeps the language an address names", () => {
    expect(linkPagePath("/es/c/la-esquina", LOCALES, "en-US")).toBe("/es/c/la-esquina");
    expect(linkPagePath("/en/c/la-esquina", LOCALES, "es")).toBe("/en/c/la-esquina");
  });

  it.each(["/c", "/c/", "/c/la-esquina/menu", "/fr/c/la-esquina", "/demo", "/es/demo/la-terraza", "/"])(
    "leaves every other page to Clerk and next-intl: %s",
    (pathname) => {
      expect(linkPagePath(pathname, LOCALES, "es")).toBeNull();
    },
  );
});

describe("linkAskErrorKey", () => {
  it.each([
    ["CHAT_NOT_AVAILABLE", "unavailable"],
    // The address stopped answering mid-chat.
    ["LINK_NOT_FOUND", "unavailable"],
    ["RATE_LIMITED", "rateLimited"],
    ["CONVERSATION_NOT_FOUND", "conversationLost"],
    // A visitor has no session: our server's own problem.
    ["UNAUTHORIZED", "failed"],
    ["NETWORK_ERROR", "failed"],
  ])("turns %s into %s", (code, key) => {
    expect(linkAskErrorKey(code)).toBe(key);
  });
});

describe("linkPageState", () => {
  it.each([
    ["LINK_NOT_FOUND", "notFound"],
    // An address no business could have, as /c/La_Esquina.
    ["VALIDATION_ERROR", "notFound"],
    ["CHAT_NOT_AVAILABLE", "unavailable"],
    ["NETWORK_ERROR", "loadError"],
    ["INTERNAL_ERROR", "loadError"],
  ])("shows %s as %s", (code, state) => {
    expect(linkPageState(code)).toBe(state);
  });
});

describe("linkCanRetry", () => {
  it.each(["failed", "network", "conversationLost"] as const)("offers to try %s again", (error) => {
    expect(linkCanRetry(error)).toBe(true);
  });

  // The per-IP limit would fail again until the hour passes (design 2e).
  it.each(["rateLimited", "unavailable", "spamBlocked"] as const)("doesn't when %s", (error) => {
    expect(linkCanRetry(error)).toBe(false);
  });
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
