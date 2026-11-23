import { NextRequest } from "next/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { GET } from "./route";

const api = vi.hoisted(() => ({ getLogo: vi.fn() }));

vi.mock("@/features/widget/widget.service", () => ({ getLogo: api.getLogo }));

const KEY = "pk_0123456789abcdef0123";
const PNG = new Uint8Array([0x89, 0x50, 0x4e, 0x47]);

function request(query = "?v=9f86d081") {
  return new NextRequest(`https://askit.site/logos/${KEY}${query}`, {
    headers: { "x-real-ip": "203.0.113.7" },
  });
}

function context() {
  return { params: Promise.resolve({ key: KEY }) };
}

beforeEach(() => {
  api.getLogo.mockReset();
});

describe("askit.site/logos (plan, 8.3f)", () => {
  it("passes the API's logo on, with the visitor's IP and its version", async () => {
    api.getLogo.mockResolvedValue({
      ok: true,
      value: new Response(PNG, {
        headers: { "Content-Type": "image/png", "Cache-Control": "public, max-age=31536000, immutable" },
      }),
    });

    const response = await GET(request(), context());

    expect(api.getLogo).toHaveBeenCalledWith(KEY, "9f86d081", "203.0.113.7");
    expect(response.status).toBe(200);
    expect(response.headers.get("content-type")).toBe("image/png");
    expect(response.headers.get("cdn-cache-control")).toBe("max-age=86400");
    expect(new Uint8Array(await response.arrayBuffer())).toEqual(PNG);
  });

  it("asks for the current logo when the address has no version", async () => {
    api.getLogo.mockResolvedValue({ ok: false, error: { code: "LOGO_NOT_FOUND" } });

    const response = await GET(request(""), context());

    expect(api.getLogo).toHaveBeenCalledWith(KEY, null, "203.0.113.7");
    expect(response.status).toBe(404);
    expect(response.headers.get("cache-control")).toBe("no-store");
  });

  it("refuses to serve anything the API sent that isn't a logo", async () => {
    api.getLogo.mockResolvedValue({
      ok: true,
      value: new Response("<script></script>", { headers: { "Content-Type": "text/html" } }),
    });

    const response = await GET(request(), context());

    expect(response.status).toBe(502);
    expect(response.headers.get("content-type")).toBeNull();
  });
});
