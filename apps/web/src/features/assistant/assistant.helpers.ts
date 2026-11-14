import { z } from "zod";
import type { ApiError } from "@/lib/api/errors";
import {
  CONTACT_VALUE_MAX_CHARS,
  PHONE_MAX_DIGITS,
  PHONE_MIN_DIGITS,
  QUESTION_MAX_CHARS,
  SUGGESTION_SLOTS,
} from "./assistant.constants";
import type {
  Assistant,
  AssistantForm,
  ContactChoice,
  ContactKind,
  FieldError,
  GeneratedQuestion,
  Locale,
  QuestionError,
  QuestionSlot,
  SaveError,
  SuggestionsForm,
} from "./assistant.types";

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

// Four slots, the questions first and the rest empty.
function toSlots(questions: readonly { en?: string | null; es?: string | null }[]): QuestionSlot[] {
  const slots = questions.slice(0, SUGGESTION_SLOTS).map(({ en, es }) => ({ en: en ?? "", es: es ?? "" }));
  return [...slots, ...Array.from({ length: SUGGESTION_SLOTS - slots.length }, () => ({ en: "", es: "" }))];
}

export function toForm(assistant: Assistant): AssistantForm {
  const owner = assistant.suggested_questions;
  return {
    name: assistant.name ?? "",
    greeting_en: assistant.greeting_en ?? "",
    greeting_es: assistant.greeting_es ?? "",
    contact: { kind: assistant.contact?.kind ?? "none", value: assistant.contact?.value ?? "" },
    suggestions: owner === null ? { mode: "askit", slots: toSlots([]) } : { mode: "own", slots: toSlots(owner) },
  };
}

// The owner's questions as the API takes them: trimmed, a missing language as
// null, and the empty slots left out.
export function toOwnerQuestions(slots: readonly QuestionSlot[]): { en: string | null; es: string | null }[] {
  return slots
    .map(({ en, es }) => ({ en: normalizeText(en) || null, es: normalizeText(es) || null }))
    .filter(({ en, es }) => en !== null || es !== null);
}

// "Write your own" starts from Askit's suggestions, unless the slots already
// hold questions of the owner's.
export function withOwnQuestions(suggestions: SuggestionsForm, askits: readonly GeneratedQuestion[] | null): SuggestionsForm {
  const isEmpty = toOwnerQuestions(suggestions.slots).length === 0;
  return { mode: "own", slots: isEmpty && askits ? toSlots(askits) : suggestions.slots };
}

// Why each slot can't be saved, as the API checks them: too long, a hidden
// character, or reading the same as an earlier one once a missing language
// takes the other's text, as a visitor would see it.
export function questionErrors(slots: readonly QuestionSlot[]): (QuestionError | null)[] {
  const seen: Record<Locale, Map<string, number>> = { en: new Map(), es: new Map() };
  return slots.map(({ en, es }, index) => {
    const texts = [normalizeText(en), normalizeText(es)];
    if (texts.some((text) => text.length > QUESTION_MAX_CHARS)) return { reason: "tooLong" };
    if (texts.some((text) => hasHiddenCharacters(text, false))) return { reason: "hiddenCharacters" };
    if (!texts[0] && !texts[1]) return null;
    for (const [locale, text] of [["en", texts[0] || texts[1]], ["es", texts[1] || texts[0]]] as const) {
      const first = seen[locale].get(text.toLowerCase());
      if (first !== undefined) return { reason: "repeated", first };
    }
    seen.en.set((texts[0] || texts[1]).toLowerCase(), index + 1);
    seen.es.set((texts[1] || texts[0]).toLowerCase(), index + 1);
    return null;
  });
}

// The questions a visitor in `locale` sees: the owner's, in that language or
// else the other, or Askit's.
export function previewQuestions(
  suggestions: SuggestionsForm,
  askits: readonly GeneratedQuestion[] | null,
  locale: Locale,
): { questions: string[]; hasFallback: boolean } {
  if (suggestions.mode === "askit") return { questions: (askits ?? []).map((question) => question[locale]), hasFallback: false };
  const other = locale === "en" ? "es" : "en";
  const owner = toOwnerQuestions(suggestions.slots);
  return {
    questions: [...new Set(owner.map((question) => question[locale] ?? question[other] ?? ""))],
    hasFallback: owner.some((question) => question[locale] === null),
  };
}

// The language a text lacks while the other one is written.
export function missingLanguage({ en, es }: QuestionSlot): Locale | null {
  const hasEn = Boolean(normalizeText(en));
  const hasEs = Boolean(normalizeText(es));
  return hasEn === hasEs ? null : hasEn ? "es" : "en";
}

// Whether saving would change anything: the texts compared as the API stores them.
export function isDirty(form: AssistantForm, saved: AssistantForm): boolean {
  const comparable = ({ name, greeting_en, greeting_es, contact, suggestions }: AssistantForm) =>
    JSON.stringify([
      normalizeText(name),
      normalizeText(greeting_en),
      normalizeText(greeting_es),
      contact.kind,
      contact.kind === "none" ? "" : normalizeText(contact.value),
      suggestions.mode === "askit" ? null : toOwnerQuestions(suggestions.slots),
    ]);
  return comparable(form) !== comparable(saved);
}

// The language whose greeting is empty while the other one is written: its
// visitors see the other's (plan, 5.6).
export function missingGreeting(form: AssistantForm): Locale | null {
  return missingLanguage({ en: form.greeting_en, es: form.greeting_es });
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
