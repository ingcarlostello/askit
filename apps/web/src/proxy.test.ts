import { unstable_doesMiddlewareMatch } from "next/experimental/testing/server";
import { type NextFetchEvent, NextRequest } from "next/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { WidgetFrame } from "./features/widget/widget.types";
import type { ApiError } from "./lib/api/errors";
import type { Result } from "./lib/result.types";
import proxy, { config } from "./proxy";

const api = vi.hoisted(() => ({ getWidgetFrame: vi.fn() }));

// The other pages go to Clerk's handler, and from it to next-intl's, which
// aren't what's tested here.
vi.mock("@clerk/nextjs/server", () => ({
  clerkMiddleware: () => () => new Response(null, { headers: { "x-handled-by": "clerk" } }),
}));
vi.mock("next-intl/middleware", () => ({ default: () => () => new Response(null) }));
vi.mock("./features/widget/widget.service", () => ({ getWidgetFrame: api.getWidgetFrame }));

const KEY = "pk_0123456789abcdef0123";
const SITE = "https://laterraza.co";
const WINDOW = `/es/embed/${KEY}?site=${encodeURIComponent(SITE)}`;
const IN_A_FRAME = { "sec-fetch-dest": "iframe" };
// Safe: only Clerk's branch reads the event, and Clerk is a stand-in here.
const EVENT = {} as NextFetchEvent;

type RequestInit = { method?: string; headers?: Record<string, string> };

// The proxy's answer to a request for `path`: Clerk's branch may give none,
// which no test here expects.
async function run(path: string, init: RequestInit = {}): Promise<Response> {
  const response = await proxy(new NextRequest(`https://askit.site${path}`, init), EVENT);
  if (!response) throw new Error(`The proxy gave no response for ${path}`);
  return response;
}

// Where a rewrite sends the request, as Next.js reads it.
function rewrittenTo(response: Response): string | null {
  return response.headers.get("x-middleware-rewrite");
}

function frame(allowedOrigins: string[]): Result<WidgetFrame, ApiError> {
  return {
    ok: true,
    value: { name: "La Terraza", color: "#c7f33c", position: "right", allowed_origins: allowedOrigins },
  };
}

beforeEach(() => {
  api.getWidgetFrame.mockReset();
});

describe("the proxy on a widget's window (ADR 0009)", () => {
  it("lets the window show only on the site it opened on", async () => {
    api.getWidgetFrame.mockResolvedValue(frame(["https://otro.co", SITE]));

    const response = await run(WINDOW, { headers: IN_A_FRAME });

    expect(api.getWidgetFrame).toHaveBeenCalledWith(KEY);
    expect(response.status).toBe(200);
    expect(response.headers.get("x-middleware-next")).toBe("1");
    expect(response.headers.get("content-security-policy")).toBe(`frame-ancestors ${SITE}`);
  });

  it("refuses a visit in the address bar, without asking the API", async () => {
    const response = await run(WINDOW, { headers: { "sec-fetch-dest": "document" } });

    expect(api.getWidgetFrame).not.toHaveBeenCalled();
    expect(response.status).toBe(403);
    expect(response.headers.get("x-middleware-next")).toBeNull();
    expect(response.headers.get("content-security-policy")).toBe("frame-ancestors 'none'");
  });

  it.each([`/es/embed/${KEY}`, `/es/embed/${KEY}?site=laterraza.co`])(
    "refuses %s, without a site to check",
    async (path) => {
      const response = await run(path, { headers: IN_A_FRAME });

      expect(api.getWidgetFrame).not.toHaveBeenCalled();
      expect(response.status).toBe(403);
      expect(response.headers.get("content-security-policy")).toBe("frame-ancestors 'none'");
    },
  );

  it("refuses a site off the business's list", async () => {
    api.getWidgetFrame.mockResolvedValue(frame(["https://otro.co"]));

    const response = await run(WINDOW, { headers: IN_A_FRAME });

    expect(response.status).toBe(403);
    expect(response.headers.get("content-security-policy")).toBe("frame-ancestors 'none'");
  });

  it.each([
    ["WIDGET_NOT_FOUND", 404],
    ["CHAT_NOT_AVAILABLE", 403],
    // Past the proxy's wait: closed, not opened.
    ["NETWORK_ERROR", 503],
  ])("answers %s with %i and no page", async (code, status) => {
    api.getWidgetFrame.mockResolvedValue({ ok: false, error: { code } });

    const response = await run(WINDOW, { headers: IN_A_FRAME });

    expect(response.status).toBe(status);
    expect(response.headers.get("x-middleware-next")).toBeNull();
    expect(response.headers.get("content-security-policy")).toBe("frame-ancestors 'none'");
  });

  it("answers a path that names no widget with 404, without asking the API", async () => {
    const response = await run(`/en/embed/not-a-key?site=${SITE}`, { headers: IN_A_FRAME });

    expect(api.getWidgetFrame).not.toHaveBeenCalled();
    expect(response.status).toBe(404);
  });

  it("lets a server action through without asking the API, never framed", async () => {
    const response = await run(WINDOW, { method: "POST", headers: IN_A_FRAME });

    expect(api.getWidgetFrame).not.toHaveBeenCalled();
    expect(response.headers.get("x-middleware-next")).toBe("1");
    expect(response.headers.get("content-security-policy")).toBe("frame-ancestors 'none'");
  });
});

describe("the proxy on a link's page (plan, 8.2)", () => {
  it("serves an address in its language as it is, before Clerk", async () => {
    const response = await run("/en/c/la-esquina");

    expect(response.headers.get("x-middleware-next")).toBe("1");
    expect(response.headers.get("x-handled-by")).toBeNull();
  });

  it("serves a shared address in the browser's language", async () => {
    const response = await run("/c/la-esquina", { headers: { "accept-language": "es-CO" } });

    expect(rewrittenTo(response)).toBe("https://askit.site/es/c/la-esquina");
  });
});

describe("the proxy's other pages", () => {
  it.each(["/es", "/en/documents", "/es/embed", "/es/demo/la-terraza"])("leaves %s to Clerk", async (path) => {
    const response = await run(path);

    expect(response.headers.get("x-handled-by")).toBe("clerk");
    expect(api.getWidgetFrame).not.toHaveBeenCalled();
  });
});

describe("the proxy's matcher", () => {
  it.each([`/es/embed/${KEY}`, `/en/embed/${KEY}`, "/c/la-esquina", "/es/c/la-esquina", "/es", "/"])(
    "runs on %s",
    (url) => {
      expect(unstable_doesMiddlewareMatch({ config, url })).toBe(true);
    },
  );

  it.each([
    "/_next/static/chunks/main.js",
    "/favicon.ico",
    "/widget.js",
    "/api/health",
    `/logos/${KEY}?v=0123abcd`,
  ])("skips %s", (url) => {
    expect(unstable_doesMiddlewareMatch({ config, url })).toBe(false);
  });
});
