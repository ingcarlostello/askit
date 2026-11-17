import { describe, expect, it } from "vitest";
import { linkAskErrorKey, linkPagePath, visitorCookie } from "./link.helpers";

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
