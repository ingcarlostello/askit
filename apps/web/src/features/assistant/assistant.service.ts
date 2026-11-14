import "server-only";
import { getTranslations } from "next-intl/server";
import { apiGet, apiPutAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { saveErrorKey } from "./assistant.helpers";
import type {
  Assistant,
  AssistantInput,
  Locale,
  PreviewSample,
  PreviewSamples,
  SaveError,
} from "./assistant.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// What the owner wrote for their assistant, and the replies a customer gets
// with it. The session is checked again here, next to the data (ADR 0004).
export async function getAssistant(): Promise<Result<Assistant, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/assistant", token);
}

// Saves the whole form at once; the API checks it again.
export async function saveAssistant(input: AssistantInput): Promise<Result<Assistant, SaveError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiPutAsOwner("/assistant", input, token);
  return result.ok ? result : { ok: false, error: saveErrorKey(result.error) };
}

// As written (ICU), so the browser fills in the name as it's typed.
async function sampleMessages(locale: Locale): Promise<PreviewSample> {
  const t = await getTranslations({ locale, namespace: "assistant.sample" });
  const raw = (key: keyof PreviewSample) => {
    const message: unknown = t.raw(key);
    return typeof message === "string" ? message : "";
  };
  return {
    greeting: raw("greeting"),
    greetingUnnamed: raw("greetingUnnamed"),
    notDocumented: raw("notDocumented"),
    offTopic: raw("offTopic"),
  };
}

// The preview's sample texts in both languages (assistant.sample).
export async function getPreviewSamples(): Promise<PreviewSamples> {
  const [en, es] = await Promise.all([sampleMessages("en"), sampleMessages("es")]);
  return { en, es };
}
