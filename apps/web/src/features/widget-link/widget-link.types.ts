import type { components } from "@/lib/api/schema";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type WidgetAndLink = components["schemas"]["WidgetAndLinkOut"];
export type LinkSettings = components["schemas"]["LinkSettingsOut"];
export type WidgetSettings = components["schemas"]["WidgetSettingsOut"];
export type WidgetSettingsInput = components["schemas"]["WidgetSettingsIn"];
export type Assistant = components["schemas"]["AssistantOut"];

// Why the link's address or switch didn't change: a key under
// widgetLink.link.errors.
export type LinkChangeError = "format" | "reserved" | "taken" | "save" | "switch";

// Why a site typed into the card didn't join the list: a key under
// widgetLink.sites.errors.
export type SiteError = "invalid" | "duplicate" | "full";

// Why the widget's settings didn't save: a site the API turned down, by its
// place in the list, or anything else.
export type SettingsSaveError = { reason: "site"; index: number } | { reason: "save" };

// Why a logo can't be the widget's: a key under widgetLink.look.logoErrors.
export type LogoError = "format" | "size" | "unreadable";
// Why the logo didn't change on saving: the image, or anything else.
export type LogoSaveError = LogoError | "save";

// The logo in the form (design 2f): the saved one, if any; a new file, shown
// from the browser until «Guardar cambios» uploads it; or the saved one, to
// remove.
export type LogoChange = { kind: "keep" } | { kind: "upload"; file: File; url: string } | { kind: "remove" };

// What «Guardar cambios» said (design 2f), in a toast.
export type SettingsNotice =
  | { kind: "saved" }
  | { kind: "failed" }
  | { kind: "siteRefused"; site: string }
  | { kind: "logoRefused"; error: LogoError };

// Who greets in the widget's preview (design 2f): the business, if it has a
// name, the greeting its visitors get, and the questions they can click,
// which may take a few seconds.
export type WidgetPreviewContent = { name: string | null; greeting: string; questions: Promise<string[]> };

// The notice above the section's cards (design 2f).
export type WidgetLinkNotice = "noName" | "noDocuments" | "demo";

// The link's QR code (design 2f): its SVG path in modules, its size in
// modules, and a PNG to print.
export type LinkQr = { path: string; size: number; png: string };
