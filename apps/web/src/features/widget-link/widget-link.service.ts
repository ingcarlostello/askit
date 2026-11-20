import "server-only";
import { apiGet, apiPutAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { addressErrorKey } from "./widget-link.helpers";
import type { LinkChangeError, WidgetAndLink } from "./widget-link.types";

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
