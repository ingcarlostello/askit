import type { components } from "@/lib/api/schema";
import type { CONTACT_CHOICES } from "./assistant.constants";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type Assistant = components["schemas"]["AssistantOut"];
export type AssistantInput = components["schemas"]["AssistantIn"];
export type ContactKind = components["schemas"]["ContactKind"];
export type Locale = components["schemas"]["Locale"];

// Askit's own suggestions, in both languages (GET /suggested-questions/generated).
export type GeneratedQuestion = components["schemas"]["SuggestedQuestion"];

// The form as the owner edits it: every text as typed, "none" for no channel,
// and Askit's suggestions or four slots of the owner's own (8.1c).
export type ContactChoice = (typeof CONTACT_CHOICES)[number];
export type QuestionSlot = { en: string; es: string };
export type SuggestionsForm = { mode: "askit" | "own"; slots: QuestionSlot[] };
export type AssistantForm = {
  name: string;
  greeting_en: string;
  greeting_es: string;
  contact: { kind: ContactChoice; value: string };
  suggestions: SuggestionsForm;
};

// Why one of the owner's questions can't be saved; `first` is the number of
// the question it repeats.
export type QuestionError =
  | { reason: "tooLong" | "hiddenCharacters" }
  | { reason: "repeated"; first: number };

// A field as the API names it in a 422, and why it can't be saved: a key under
// assistant.errors, or under the kind's own messages for the contact channel.
export type AssistantField = "name" | "greeting_en" | "greeting_es" | "contact";
export type FieldError = "tooLong" | "hiddenCharacters" | "missing" | "invalid";
export type FieldErrors = Partial<Record<AssistantField, FieldError>>;

// Why saving failed: a key under assistant.save, except contactInvalid, which
// the contact channel shows as its kind's own message.
export type SaveError = "failed" | "signedOut" | "contactInvalid";

// The preview's sample texts (assistant.sample) in each language, as written
// (ICU): it shows the chat in the language picked, whatever the dashboard's.
export type PreviewSample = Record<"greeting" | "greetingUnnamed" | "notDocumented" | "offTopic", string>;
export type PreviewSamples = Record<Locale, PreviewSample>;
