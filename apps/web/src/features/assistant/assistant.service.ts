import "server-only";
import { getTranslations } from "next-intl/server";
import { apiGet, apiPutAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { GENERATED_QUESTIONS_TIMEOUT_MS } from "./assistant.constants";
import { saveErrorKey } from "./assistant.helpers";
import type {
  Assistant,
  AssistantInput,
  GeneratedQuestion,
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

// Askit's own suggestions in both languages, for the editor. The model may
// write them first, so they're awaited only where they show. Null if they
// couldn't load: the owner can still write theirs.
export async function listGeneratedQuestions(): Promise<GeneratedQuestion[] | null> {
  const token = await getSessionToken();
  if (token === null) return null;
  const result = await apiGet(
    "/suggested-questions/generated",
    token,
    {},
    { timeoutMs: GENERATED_QUESTIONS_TIMEOUT_MS },
  );
  return result.ok ? result.value.questions : null;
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
