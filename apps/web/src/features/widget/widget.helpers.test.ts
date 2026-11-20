import { describe, expect, it } from "vitest";
import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";
import {
  embedPath,
  embedRefusal,
  embedSite,
  frameAncestors,
  logoErrorStatus,
  logoHeaders,
  siteParam,
  widgetPageState,
} from "./widget.helpers";
import type { WidgetFrame } from "./widget.types";

const LOCALES = ["en", "es"] as const;
const KEY = "pk_0123456789abcdef0123";
const SITE = "https://laterraza.co";

function frame(allowedOrigins: string[]): Result<WidgetFrame, ApiError> {
  return {
    ok: true,
    value: { name: "La Terraza", color: "#c7f33c", position: "right", allowed_origins: allowedOrigins },
  };
}

function failed(code: string): Result<WidgetFrame, ApiError> {
  return { ok: false, error: { code } };
}

describe("embedPath", () => {
  it("finds the widget's key in its window's path", () => {
    expect(embedPath(`/es/embed/${KEY}`, LOCALES)).toEqual({ key: KEY });
    expect(embedPath(`/en/embed/${KEY}`, LOCALES)).toEqual({ key: KEY });
  });

  it.each([`/es/embed/`, `/es/embed/pk_123`, `/es/embed/PK_0123456789ABCDEF0123`, `/es/embed/${KEY}/x`])(
    "answers %s as a window that names no widget",
    (pathname) => {
      expect(embedPath(pathname, LOCALES)).toEqual({ key: null });
    },
  );

  it.each(["/es/embed", `/embed/${KEY}`, `/fr/embed/${KEY}`, "/es/c/la-esquina", "/es/embedded/x", "/"])(
    "leaves %s to the rest of the proxy",
    (pathname) => {
      expect(embedPath(pathname, LOCALES)).toBeNull();
    },
  );
});

describe("embedSite", () => {
  it("takes the origin a window opened on, in a frame or from its own page", () => {
    expect(embedSite("iframe", SITE)).toBe(SITE);
    expect(embedSite("empty", SITE)).toBe(SITE);
    // A browser that doesn't send Sec-Fetch-Dest: frame-ancestors still holds.
    expect(embedSite(null, SITE)).toBe(SITE);
    // A browser gives an accented domain's origin in ASCII, as the API keeps it.
    expect(embedSite("iframe", "https://xn--caf-dma.co")).toBe("https://xn--caf-dma.co");
    expect(embedSite("iframe", "http://127.0.0.1:5500")).toBe("http://127.0.0.1:5500");
  });

  it("refuses a visit in the address bar", () => {
    expect(embedSite("document", SITE)).toBeNull();
  });

  it.each([
    null,
    "",
    "laterraza.co",
    "https://laterraza.co/",
    "https://laterraza.co/menu",
    "https://LATERRAZA.co",
    "https://laterraza.co:443",
    "https://laterraza.co frame-ancestors *",
    "https://laterraza.co;script-src",
    "https://user@laterraza.co",
    "https://xn--caf-dma.co/",
    "javascript:alert(1)",
    "ftp://laterraza.co",
  ])("refuses %s, which isn't exactly an origin", (site) => {
    expect(embedSite("iframe", site)).toBeNull();
  });
});

describe("embedRefusal", () => {
  it("lets the window show on a site of its business's list", () => {
    expect(embedRefusal(frame(["https://otro.co", SITE]), SITE)).toBeNull();
  });

  it("refuses a site off the list", () => {
    expect(embedRefusal(frame(["https://otro.co"]), SITE)).toBe(403);
    expect(embedRefusal(frame([`${SITE}.evil.co`]), SITE)).toBe(403);
  });

  it.each([
    ["WIDGET_NOT_FOUND", 404],
    ["VALIDATION_ERROR", 404],
    // Off, without sites, or out of questions: the API doesn't say which.
    ["CHAT_NOT_AVAILABLE", 403],
    // Not answered in time, or not at all: closed, not opened.
    ["NETWORK_ERROR", 503],
    ["UNEXPECTED_ERROR", 503],
  ])("answers %s with %i", (code, status) => {
    expect(embedRefusal(failed(code), SITE)).toBe(status);
  });
});

describe("frameAncestors", () => {
  it("names only the site the window opened on", () => {
    expect(frameAncestors(SITE)).toBe("frame-ancestors https://laterraza.co");
  });

  it("names none for a refused window", () => {
    expect(frameAncestors(null)).toBe("frame-ancestors 'none'");
  });
});

describe("siteParam", () => {
  it("reads ?site= once", () => {
    expect(siteParam(SITE)).toBe(SITE);
    expect(siteParam([SITE, "https://otro.co"])).toBe("");
    expect(siteParam(undefined)).toBe("");
  });
});

describe("logoHeaders", () => {
  const IMMUTABLE = "public, max-age=31536000, immutable";

  it("lets Vercel's CDN keep a logo at its current version for a day", () => {
    const headers = logoHeaders("image/png", IMMUTABLE);

    expect(headers && Object.fromEntries(headers)).toEqual({
      "content-type": "image/png",
      "cache-control": IMMUTABLE,
      "cdn-cache-control": "max-age=86400",
    });
  });

  it("checks a logo at any other version on every use, without the CDN", () => {
    const headers = logoHeaders("image/webp", "no-cache");

    expect(headers && Object.fromEntries(headers)).toEqual({
      "content-type": "image/webp",
      "cache-control": "no-cache",
    });
  });

  it.each([null, "text/html", "image/svg+xml", "image/png; charset=utf-8"])(
    "serves nothing as a logo with the type %s",
    (contentType) => {
      expect(logoHeaders(contentType, IMMUTABLE)).toBeNull();
    },
  );
});

describe("logoErrorStatus", () => {
  it.each([
    ["LOGO_NOT_FOUND", 404],
    ["VALIDATION_ERROR", 404],
    ["RATE_LIMITED", 429],
    ["NETWORK_ERROR", 503],
  ])("answers %s with %i", (code, status) => {
    expect(logoErrorStatus(code)).toBe(status);
  });
});

describe("widgetPageState", () => {
  it.each([
    ["WIDGET_NOT_FOUND", "notFound"],
    ["VALIDATION_ERROR", "notFound"],
    ["CHAT_NOT_AVAILABLE", "unavailable"],
    // The site left the list after the proxy's check.
    ["SITE_NOT_ALLOWED", "unavailable"],
    ["NETWORK_ERROR", "loadError"],
  ])("shows %s as %s", (code, state) => {
    expect(widgetPageState(code)).toBe(state);
  });
});
