import { describe, expect, it } from "vitest";
import { linkAddressSchema } from "./widget-link.schemas";
import {
  addressErrorKey,
  linkQr,
  linkUrl,
  shownUrl,
  widgetLinkNotice,
  widgetSnippet,
} from "./widget-link.helpers";

const APP = "https://askit.site";

describe("the section's addresses", () => {
  it("opens the link at askit.site/c/<address>, and shows it without the protocol", () => {
    const url = linkUrl(APP, "la-terraza");

    expect([url, shownUrl(url)]).toEqual(["https://askit.site/c/la-terraza", "askit.site/c/la-terraza"]);
    expect(shownUrl(linkUrl(APP, ""))).toBe("askit.site/c/");
  });

  it("gives the owner the line to paste, with the widget's key", () => {
    expect(widgetSnippet(APP, "pk_0123456789abcdef0123")).toBe(
      '<script src="https://askit.site/widget.js" data-key="pk_0123456789abcdef0123" async></script>',
    );
  });
});

describe("linkQr", () => {
  it("draws the link's QR as a path, with a PNG to print", () => {
    const qr = linkQr("https://askit.site/c/la-terraza");

    expect(qr.size).toBeGreaterThanOrEqual(21);
    expect(qr.path).toMatch(/^M/);
    expect(qr.png).toMatch(/^data:image\/png;base64,/);
  });

  it("draws a different code for a different link", () => {
    expect(linkQr("https://askit.site/c/la-terraza").path).not.toBe(linkQr("https://askit.site/c/la-esquina").path);
  });
});

describe("addressErrorKey", () => {
  it.each([
    [{ code: "INVALID_LINK_ADDRESS", params: { reason: "format" } }, "format"],
    [{ code: "INVALID_LINK_ADDRESS", params: { reason: "reserved" } }, "reserved"],
    [{ code: "LINK_ADDRESS_TAKEN" }, "taken"],
    // Set meanwhile in another tab, or anything else: the page says to try again.
    [{ code: "LINK_ADDRESS_ALREADY_SET" }, "save"],
    [{ code: "NETWORK_ERROR" }, "save"],
  ])("says %o as %s", (error, key) => {
    expect(addressErrorKey(error)).toBe(key);
  });
});

describe("widgetLinkNotice", () => {
  it.each([
    [{ is_demo: true, has_name: true }, true, "demo"],
    [{ is_demo: false, has_name: false }, true, "noName"],
    [{ is_demo: false, has_name: true }, false, "noDocuments"],
    [{ is_demo: false, has_name: true }, true, null],
  ])("for %o, with ready documents %s, shows %s", (settings, hasReadyDocuments, notice) => {
    expect(widgetLinkNotice(settings, hasReadyDocuments)).toBe(notice);
  });
});

describe("linkAddressSchema", () => {
  it("takes an address as the API does, in lowercase", () => {
    expect(linkAddressSchema.parse("  La-Terraza ")).toBe("la-terraza");
  });

  it.each(["la", "la terraza", "-la-terraza", "la--terraza", "la_terraza", "a".repeat(41)])("refuses %s", (address) => {
    expect(linkAddressSchema.safeParse(address).success).toBe(false);
  });
});
