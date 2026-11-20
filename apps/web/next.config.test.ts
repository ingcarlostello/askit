import { unstable_getResponseFromNextConfig } from "next/experimental/testing/server";
import { describe, expect, it, vi } from "vitest";
import { routing } from "@/i18n/routing";
import nextConfig from "./next.config";

// Only the headers are tested here: Sentry's and next-intl's wrappers return
// the config as it came.
vi.mock("@sentry/nextjs/config", () => ({ withSentryConfig: (config: unknown) => config }));
vi.mock("next-intl/plugin", () => ({ default: () => (config: unknown) => config }));

const WINDOW = "/embed/pk_0123456789abcdef0123?site=https%3A%2F%2Flaterraza.co";

// The headers Next.js adds from this config, matched as Next.js matches them.
async function headersOf(path: string): Promise<Headers> {
  const response = await unstable_getResponseFromNextConfig({ url: `https://askit.site${path}`, nextConfig });
  return response.headers;
}

describe("next.config's headers (plan, 7n and 8.3e)", () => {
  it.each(["/", "/es", "/en/documents", "/es/demo/la-terraza", "/es/c/la-esquina", "/c/la-esquina", "/es/embed", "/es/embedded", "/embed/pk_0123456789abcdef0123", "/fr/embed/x"])(
    "keep %s out of other sites' frames",
    async (path) => {
      const headers = await headersOf(path);

      expect(headers.get("x-frame-options")).toBe("SAMEORIGIN");
      expect(headers.get("content-security-policy")).toBe("frame-ancestors 'self'");
    },
  );

  it.each(routing.locales)("leave the framing of a window in /%s/embed/ to the proxy", async (locale) => {
    const headers = await headersOf(`/${locale}${WINDOW}`);

    expect(headers.get("x-frame-options")).toBeNull();
    expect(headers.get("content-security-policy")).toBeNull();
  });

  it("let browsers and the CDN keep the widget's loader 5 minutes (8.3g)", async () => {
    const headers = await headersOf("/widget.js");

    expect(headers.get("cache-control")).toBe("public, max-age=300");
  });

  it.each(["/es", `/es${WINDOW}`])("send the other security headers on %s too", async (path) => {
    const headers = await headersOf(path);

    expect(headers.get("x-content-type-options")).toBe("nosniff");
    expect(headers.get("referrer-policy")).toBe("strict-origin-when-cross-origin");
    expect(headers.get("permissions-policy")).toBe("camera=(), microphone=(), geolocation=()");
  });
});
