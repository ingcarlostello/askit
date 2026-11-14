import { describe, expect, it } from "vitest";
import { assistantFormSchema, fieldErrorsOf } from "./assistant.schemas";
import type { AssistantForm, FieldErrors } from "./assistant.types";

const FORM: AssistantForm = {
  name: "La Terraza",
  greeting_en: "Hi! Ask me about the menu.",
  greeting_es: "¡Hola! Pregúntame por la carta.",
  contact: { kind: "whatsapp", value: "+57 300 000 0000" },
  suggestions: { mode: "askit", slots: [] },
};

function errorsOf(form: AssistantForm): FieldErrors {
  const parsed = assistantFormSchema.safeParse(form);
  return parsed.success ? {} : fieldErrorsOf(parsed.error.issues);
}

describe("assistantFormSchema", () => {
  it("turns the form into what the API takes: trimmed, and null when blank or none", () => {
    const parsed = assistantFormSchema.parse({
      ...FORM,
      name: "  La Terraza  ",
      greeting_en: "   ",
      contact: { kind: "none", value: "leftover" },
    });

    expect(parsed).toEqual({
      name: "La Terraza",
      greeting_en: null,
      greeting_es: FORM.greeting_es,
      contact: null,
      suggested_questions: null,
    });
  });

  it("keeps the channel's value as typed, trimmed", () => {
    expect(assistantFormSchema.parse(FORM).contact).toEqual({ kind: "whatsapp", value: "+57 300 000 0000" });
  });

  it.each([
    ["a name over 60 characters", { name: "a".repeat(61) }, { name: "tooLong" }],
    ["a name on two lines", { name: "La\nTerraza" }, { name: "hiddenCharacters" }],
    ["a greeting over 300 characters", { greeting_es: "a".repeat(301) }, { greeting_es: "tooLong" }],
    ["a greeting with a tab", { greeting_en: "Hi!\tWelcome." }, { greeting_en: "hiddenCharacters" }],
    ["a channel without its value", { contact: { kind: "phone", value: " " } }, { contact: "missing" }],
    ["an email that isn't one", { contact: { kind: "email", value: "hola@" } }, { contact: "invalid" }],
  ] as const)("names the field of %s, and why", (_case, changes, errors) => {
    expect(errorsOf({ ...FORM, ...changes })).toEqual(errors);
  });

  it("names every field that can't be saved", () => {
    const errors = errorsOf({ ...FORM, name: "a".repeat(61), contact: { kind: "url", value: "laterraza.example" } });

    expect(errors).toEqual({ name: "tooLong", contact: "invalid" });
  });

  it("allows a greeting on several lines", () => {
    expect(errorsOf({ ...FORM, greeting_es: "¡Hola!\nPregúntame por la carta." })).toEqual({});
  });
});

describe("the suggested questions in the form", () => {
  const slots = (...pairs: [string, string][]) => pairs.map(([en, es]) => ({ en, es }));

  it("send Askit's as null, and the owner's without their empty slots", () => {
    const askits = assistantFormSchema.parse(FORM);
    const own = assistantFormSchema.parse({
      ...FORM,
      suggestions: { mode: "own", slots: slots([" Hours? ", ""], ["", ""], ["", "¿Música?"]) },
    });
    const none = assistantFormSchema.parse({ ...FORM, suggestions: { mode: "own", slots: slots(["", ""]) } });

    expect(askits.suggested_questions).toBeNull();
    expect(own.suggested_questions).toEqual([
      { en: "Hours?", es: null },
      { en: null, es: "¿Música?" },
    ]);
    expect(none.suggested_questions).toEqual([]);
  });

  it("turn down two that read the same, but not while Askit's are used", () => {
    const repeated = slots(["¿Horario?", ""], ["", "¿horario?"]);

    expect(assistantFormSchema.safeParse({ ...FORM, suggestions: { mode: "own", slots: repeated } }).success).toBe(false);
    expect(assistantFormSchema.safeParse({ ...FORM, suggestions: { mode: "askit", slots: repeated } }).success).toBe(true);
  });
});
