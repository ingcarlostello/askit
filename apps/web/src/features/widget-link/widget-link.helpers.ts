import { generate } from "lean-qr";
import { toPngDataURL } from "lean-qr/extras/node_export";
import { toSvgPath } from "lean-qr/extras/svg";
import type { ApiError } from "@/lib/api/errors";
import { LINK_PATH } from "@/lib/site.constants";
import type { LinkChangeError, LinkQr, WidgetAndLink, WidgetLinkNotice } from "./widget-link.types";

// A business's public link (plan, 8.2), as visitors open it.
export function linkUrl(appUrl: string, address: string): string {
  return new URL(`${LINK_PATH}/${address}`, appUrl).href;
}

// A link as the card shows it, without its protocol (design 2f).
export function shownUrl(url: string): string {
  const { host, pathname } = new URL(url);
  return `${host}${pathname}`;
}

// The line an owner pastes into their site (plan, 8.3): the loader, with the
// widget's key.
export function widgetSnippet(appUrl: string, key: string): string {
  return `<script src="${new URL("/widget.js", appUrl).href}" data-key="${key}" async></script>`;
}

// The link's QR code (design 2f), drawn on the server: a path for the page,
// and a PNG to print, black on white with its quiet zone. Server only: the
// PNG is compressed with node:zlib.
export function linkQr(url: string): LinkQr {
  const code = generate(url);
  return {
    path: toSvgPath(code),
    size: code.size,
    png: toPngDataURL(code, { on: [0, 0, 0], off: [255, 255, 255], pad: 4, scale: 16 }),
  };
}

// The API's refusal of an address, as the card says it (plan, 8.3a2).
export function addressErrorKey(error: ApiError): LinkChangeError {
  if (error.code === "LINK_ADDRESS_TAKEN") return "taken";
  if (error.code !== "INVALID_LINK_ADDRESS") return "save";
  return error.params?.reason === "reserved" ? "reserved" : "format";
}

// The notice above the cards (design 2f): a demo business has nothing to
// publish, one without a name can't publish yet, and one without a ready
// document can, but answers "That's not in my database" to everything.
export function widgetLinkNotice(
  settings: Pick<WidgetAndLink, "is_demo" | "has_name">,
  hasReadyDocuments: boolean,
): WidgetLinkNotice | null {
  if (settings.is_demo) return "demo";
  if (!settings.has_name) return "noName";
  return hasReadyDocuments ? null : "noDocuments";
}
