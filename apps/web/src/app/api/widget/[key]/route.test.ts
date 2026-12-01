import { NextRequest } from "next/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { GET } from "./route";

const api = vi.hoisted(() => ({ getWidgetFrame: vi.fn() }));

vi.mock("@/features/widget/widget.service", () => ({ getWidgetFrame: api.getWidgetFrame }));
// The texts' keys, with their values, stand in for the messages.
vi.mock("next-intl/server", () => ({
  getTranslations: async ({ locale }: { locale: string }) => (key: string, values?: Record<string, string>) =>
    `${locale}:${key}${values ? `:${values.business}` : ""}`,
}));

const KEY = "pk_0123456789abcdef0123";
const SITE = "https://laterraza.co";

function request(origin: string | null, query = "?locale=es", fetchSite = "cross-site") {
  return new NextRequest(`https://askit.site/api/widget/${KEY}${query}`, {
    headers: { "sec-fetch-site": fetchSite, ...(origin === null ? {} : { origin }) },
  });
}

function context(key = KEY) {
  return { params: Promise.resolve({ key }) };
}

function frame(allowedOrigins: string[]) {
  return {
    ok: true,
    value: { name: "La Terraza", color: "#b5502b", position: "left", allowed_origins: allowedOrigins },
  };
}

beforeEach(() => {
  api.getWidgetFrame.mockReset();
});

describe("askit.site/api/widget (plan, 8.3g)", () => {
  it("tells a page on a listed site how to draw the bubble, readable only there", async () => {
    api.getWidgetFrame.mockResolvedValue(frame([SITE]));

    const response = await GET(request(SITE), context());

    expect(response.status).toBe(200);
    expect(response.headers.get("access-control-allow-origin")).toBe(SITE);
    expect(response.headers.get("vary")).toBe("Origin");
    expect(response.headers.get("cache-control")).toBe("private, max-age=60");
    expect(await response.json()).toEqual({
      name: "La Terraza",
      color: "#b5502b",
      position: "left",
      texts: {
        open: "es:bubble.open:La Terraza",
        openUnread: "es:bubble.openUnread:La Terraza",
        close: "es:bubble.close",
        window: "es:window:La Terraza",
        failedTitle: "es:openFailed.title",
        failedDetail: "es:openFailed.detail",
        dismiss: "es:openFailed.close",
        retry: "es:openFailed.retry",
      },
    });
  });

  it("answers in English for a language the app doesn't have", async () => {
    api.getWidgetFrame.mockResolvedValue(frame([SITE]));

    const body = await (await GET(request(SITE, "?locale=fr"), context())).json();

    expect(body.texts.close).toBe("en:bubble.close");
  });

  // A same-origin GET carries no Origin: askit.site's own landing is known by
  // Sec-Fetch-Site, which no script can set either.
  it("tells askit.site's own pages how to draw the bubble when askit.site is listed", async () => {
    api.getWidgetFrame.mockResolvedValue(frame(["https://askit.site"]));

    const response = await GET(request(null, "?locale=es", "same-origin"), context());

    expect(response.status).toBe(200);
    expect(response.headers.get("access-control-allow-origin")).toBe("https://askit.site");
  });

  it("draws no bubble on askit.site's own pages when askit.site isn't listed", async () => {
    api.getWidgetFrame.mockResolvedValue(frame([SITE]));

    const response = await GET(request(null, "?locale=es", "same-origin"), context());

    expect(response.status).toBe(403);
  });

  it.each([
    ["without an Origin", null],
    ["from a site off the list", "https://otro.co"],
    ["from something that isn't an origin", "null"],
  ])("draws no bubble %s", async (_case, origin) => {
    api.getWidgetFrame.mockResolvedValue(frame([SITE]));

    const response = await GET(request(origin), context());

    expect(response.status).toBe(403);
    expect(response.headers.get("access-control-allow-origin")).toBeNull();
    expect(await response.text()).toBe("");
  });

  it.each([
    ["CHAT_NOT_AVAILABLE", 403],
    ["WIDGET_NOT_FOUND", 404],
    ["NETWORK_ERROR", 503],
  ])("answers %s with %i and no CORS", async (code, status) => {
    api.getWidgetFrame.mockResolvedValue({ ok: false, error: { code } });

    const response = await GET(request(SITE), context());

    expect(response.status).toBe(status);
    expect(response.headers.get("access-control-allow-origin")).toBeNull();
  });

  it("asks the API nothing for a key no widget could have", async () => {
    const response = await GET(request(SITE), context("not-a-key"));

    expect(api.getWidgetFrame).not.toHaveBeenCalled();
    expect(response.status).toBe(404);
  });
});
