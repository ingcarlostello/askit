import { z } from "zod";
import type { ApiError } from "@/lib/api/errors";
import { CONTACT_VALUE_MAX_CHARS, PHONE_MAX_DIGITS, PHONE_MIN_DIGITS } from "./assistant.constants";
import type { Assistant, AssistantForm, ContactChoice, ContactKind, FieldError, Locale, SaveError } from "./assistant.types";

// Characters that can hide text or change how it reads, as the API rejects
// them: control and format characters, surrogates, line and paragraph
// separators. A greeting keeps its line breaks, and every text the joiner of
// emoji such as the chef.
const HIDDEN = /[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u;
const ZERO_WIDTH_JOINER = String.fromCodePoint(0x200d);
const PHONE = /^\+[0-9 ().-]+$/;
const EMAIL = z.email();
const WEB_ADDRESS = z.url({ protocol: /^https?$/ });

// A text as the API stores it: line breaks as \n, composed (NFC) and trimmed.
export function normalizeText(value: string): string {
  return value.replace(/\r\n?/g, "\n").normalize("NFC").trim();
}

export function hasHiddenCharacters(text: string, allowsLineBreaks: boolean): boolean {
  return [...text].some(
    (char) => HIDDEN.test(char) && char !== ZERO_WIDTH_JOINER && !(allowsLineBreaks && char === "\n"),
  );
}

export function isPhoneNumber(value: string): boolean {
  const digits = value.replace(/[^0-9]/g, "").length;
  return PHONE.test(value) && digits >= PHONE_MIN_DIGITS && digits <= PHONE_MAX_DIGITS;
}

function isContactValue(kind: ContactKind, value: string): boolean {
  if (kind === "email") return EMAIL.safeParse(value).success;
  if (kind === "url") return WEB_ADDRESS.safeParse(value).success;
  return isPhoneNumber(value);
}

// Why the contact channel can't be saved, or null: its value is missing, or
// isn't what its kind asks for.
export function contactError(kind: ContactChoice, value: string): FieldError | null {
  if (kind === "none") return null;
  const text = normalizeText(value);
  if (!text) return "missing";
  if (text.length > CONTACT_VALUE_MAX_CHARS) return "tooLong";
  if (hasHiddenCharacters(text, false)) return "hiddenCharacters";
  return isContactValue(kind, text) ? null : "invalid";
}

// The channel after picking a kind: a number stays between WhatsApp and phone;
// any other value doesn't fit the new kind, so it starts empty.
export function withContactKind(contact: AssistantForm["contact"], kind: ContactChoice): AssistantForm["contact"] {
  const isNumber = (choice: ContactChoice) => choice === "whatsapp" || choice === "phone";
  return { kind, value: isNumber(kind) && isNumber(contact.kind) ? contact.value : "" };
}

export function toForm(assistant: Assistant): AssistantForm {
  return {
    name: assistant.name ?? "",
    greeting_en: assistant.greeting_en ?? "",
    greeting_es: assistant.greeting_es ?? "",
    contact: { kind: assistant.contact?.kind ?? "none", value: assistant.contact?.value ?? "" },
  };
}

// Whether saving would change anything: the texts compared as the API stores them.
export function isDirty(form: AssistantForm, saved: AssistantForm): boolean {
  const comparable = ({ name, greeting_en, greeting_es, contact }: AssistantForm) =>
    JSON.stringify([
      normalizeText(name),
      normalizeText(greeting_en),
      normalizeText(greeting_es),
      contact.kind,
      contact.kind === "none" ? "" : normalizeText(contact.value),
    ]);
  return comparable(form) !== comparable(saved);
}

// The language whose greeting is empty while the other one is written: its
// visitors see the other's (plan, 5.6).
export function missingGreeting(form: AssistantForm): Locale | null {
  const en = normalizeText(form.greeting_en);
  const es = normalizeText(form.greeting_es);
  if (en && !es) return "es";
  if (es && !en) return "en";
  return null;
}

// The greeting a visitor in `locale` gets: theirs, the other language's, or
// none (Askit's).
export function greetingFor(form: AssistantForm, locale: Locale): { text: string | null; isFallback: boolean } {
  const own = normalizeText(locale === "en" ? form.greeting_en : form.greeting_es);
  const other = normalizeText(locale === "en" ? form.greeting_es : form.greeting_en);
  if (own) return { text: own, isFallback: false };
  return { text: other || null, isFallback: Boolean(other) };
}

// "La Terraza" → "LT": the first and the last word's first letter.
export function initialsOf(name: string): string {
  const words = name.trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return "";
  const first = [...words[0]][0];
  const last = words.length > 1 ? [...words[words.length - 1]][0] : "";
  return (first + last).toUpperCase();
}

// The API checks everything again; its email check is stricter than the form's,
// so a contact value can still come back as invalid.
export function saveErrorKey({ code, params }: ApiError): SaveError {
  if (code === "UNAUTHORIZED") return "signedOut";
  const fields = params?.fields;
  if (code === "VALIDATION_ERROR" && Array.isArray(fields) && fields.includes("contact")) {
    return "contactInvalid";
  }
  return "failed";
}
