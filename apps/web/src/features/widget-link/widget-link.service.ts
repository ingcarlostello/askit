import "server-only";
import {
  apiDeleteAsOwner,
  apiGet,
  apiPutAsOwner,
  apiPutFileAsOwner,
  type ApiError,
} from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { addressErrorKey } from "./widget-link.helpers";
import type {
  LinkChangeError,
  LogoSaveError,
  SettingsSaveError,
  WidgetAndLink,
  WidgetSettings,
  WidgetSettingsInput,
} from "./widget-link.types";
import { logoSaveError, settingsSaveError } from "./widget-settings.helpers";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The section's state (plan, 8.3a2): the widget's key, the link's address and
// switch, and whether the business can publish. The session is checked again
// here, next to the data (ADR 0004).
export async function getWidgetAndLink(): Promise<Result<WidgetAndLink, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/widget", token);
}

// Whether the assistant has a ready document, for the section's notice
// (design 2f). Not knowing shows no notice.
export async function hasReadyDocuments(): Promise<boolean> {
  const token = await getSessionToken();
  if (token === null) return true;
  const result = await apiGet("/documents", token);
  return !result.ok || result.value.documents.some((document) => document.status === "ready");
}

// Sets the link's address, once (design 2f). The API checks it again, and
// that no other business has it.
export async function setLinkAddress(address: string): Promise<Result<WidgetAndLink, LinkChangeError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "save" };
  const result = await apiPutAsOwner("/widget/link", { address }, token);
  return result.ok ? result : { ok: false, error: addressErrorKey(result.error) };
}

// Turns the link on or off, at once (design 2f).
export async function setLinkEnabled(enabled: boolean): Promise<Result<WidgetAndLink, LinkChangeError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "switch" };
  const result = await apiPutAsOwner("/widget/link", { enabled }, token);
  return result.ok ? result : { ok: false, error: "switch" };
}

// Saves the widget's switch, look and sites together (design 2f). The API
// keeps each site as its origin, once.
export async function saveWidgetSettings(
  settings: WidgetSettingsInput,
): Promise<Result<WidgetSettings, SettingsSaveError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: { reason: "save" } };
  const result = await apiPutAsOwner("/widget/settings", settings, token);
  return result.ok ? { ok: true, value: result.value.widget } : { ok: false, error: settingsSaveError(result.error) };
}

// The logo of the widget and the link (design 2f), with its version, which
// its address carries. The API checks its format by its real content too.
export async function uploadWidgetLogo(file: File): Promise<Result<string | null, LogoSaveError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "save" };
  const result = await apiPutFileAsOwner("/widget/logo", file, token);
  return result.ok ? { ok: true, value: result.value.logo_version } : { ok: false, error: logoSaveError(result.error) };
}

// Removes the logo: the business's initials show instead.
export async function removeWidgetLogo(): Promise<Result<null, LogoSaveError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "save" };
  const result = await apiDeleteAsOwner("/widget/logo", token);
  return result.ok ? { ok: true, value: null } : { ok: false, error: "save" };
}
