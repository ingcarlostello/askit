import { describe, expect, it } from "vitest";
import {
  contactError,
  greetingFor,
  hasHiddenCharacters,
  initialsOf,
  isDirty,
  isPhoneNumber,
  missingGreeting,
  missingLanguage,
  normalizeText,
  previewQuestions,
  questionErrors,
  saveErrorKey,
  toForm,
  toOwnerQuestions,
  withContactKind,
  withOwnQuestions,
} from "./assistant.helpers";
import type { Assistant, AssistantForm, QuestionSlot } from "./assistant.types";

const char = (codePoint: number) => String.fromCodePoint(codePoint);
const CHEF = `${char(0x1f468)}${char(0x200d)}${char(0x1f373)}`;

const FORM: AssistantForm = {
  name: "La Terraza",
  greeting_en: "Hi!",
  greeting_es: "¡Hola!",
  contact: { kind: "whatsapp", value: "+57 300 000 0000" },
  suggestions: { mode: "askit", slots: [] },
};

describe("normalizeText", () => {
  it("trims, composes and keeps line breaks as the API stores them", () => {
    expect(normalizeText(`  Cafe${char(0x301)} \r\nCentral \n`)).toBe("Café \nCentral");
  });
});

describe("hasHiddenCharacters", () => {
  it.each([
    ["a tab", "La\tTerraza"],
    ["a bidi override", `La ${char(0x202e)}azarreT`],
    ["a zero-width space", `La${char(0x200b)}Terraza`],
    ["a byte order mark", `${char(0xfeff)}La Terraza`],
    ["a line separator", `La${char(0x2028)}Terraza`],
  ])("finds %s", (_case, text) => {
    expect(hasHiddenCharacters(text, true)).toBe(true);
  });

  it("allows a line break only where the text can have one", () => {
    expect(hasHiddenCharacters("¡Hola!\nBienvenido", true)).toBe(false);
    expect(hasHiddenCharacters("La\nTerraza", false)).toBe(true);
  });

  it("keeps emoji joined by the zero-width joiner", () => {
    expect(hasHiddenCharacters(`Cocina ${CHEF}`, false)).toBe(false);
  });
});

describe("isPhoneNumber", () => {
  it.each(["+57 300 000 0000", "+573000000000", "+57 (607) 000-0000", "+1 212.555.0100"])("accepts %s", (value) => {
    expect(isPhoneNumber(value)).toBe(true);
  });

  it.each(["300 000 0000", "+57 300", "+57 300 000 0000 0000", "+57 300 000 000a"])("rejects %s", (value) => {
    expect(isPhoneNumber(value)).toBe(false);
  });
});

describe("contactError", () => {
  it("has nothing to check without a channel", () => {
    expect(contactError("none", "")).toBeNull();
  });

  it.each([
    ["whatsapp", "+57 300 000 0000"],
    ["phone", "+57 601 000 0000"],
    ["email", "hola@laterraza.example"],
    ["url", "https://laterraza.example/contacto"],
    ["url", "http://laterraza.example"],
  ] as const)("accepts a %s value", (kind, value) => {
    expect(contactError(kind, `  ${value}  `)).toBeNull();
  });

  it.each([
    ["whatsapp", "   ", "missing"],
    ["whatsapp", "300 000 0000", "invalid"],
    ["email", "hola@", "invalid"],
    ["url", "laterraza.example", "invalid"],
    ["url", "ftp://laterraza.example", "invalid"],
    ["url", `https://laterraza.example/${"a".repeat(200)}`, "tooLong"],
    ["phone", `+57 300 000${char(0x200b)}0000`, "hiddenCharacters"],
  ] as const)("turns down a %s value %j: %s", (kind, value, error) => {
    expect(contactError(kind, value)).toBe(error);
  });
});

describe("withContactKind", () => {
  it("keeps the number between WhatsApp and phone", () => {
    expect(withContactKind(FORM.contact, "phone")).toEqual({ kind: "phone", value: "+57 300 000 0000" });
  });

  it.each(["email", "url", "none"] as const)("starts %s empty", (kind) => {
    expect(withContactKind(FORM.contact, kind)).toEqual({ kind, value: "" });
  });
});

describe("isDirty", () => {
  it("compares the texts as the API stores them", () => {
    const retyped = { ...FORM, name: "  La Terraza ", contact: { kind: "whatsapp" as const, value: "+57 300 000 0000 " } };

    expect(isDirty(retyped, FORM)).toBe(false);
    expect(isDirty({ ...FORM, greeting_es: "¡Hola! Bienvenido." }, FORM)).toBe(true);
  });

  it("ignores a value typed for no channel", () => {
    const none = { ...FORM, contact: { kind: "none" as const, value: "" } };

    expect(isDirty({ ...none, contact: { kind: "none", value: "leftover" } }, none)).toBe(false);
  });
});

describe("greetings", () => {
  it("finds the language left empty while the other is written", () => {
    expect(missingGreeting({ ...FORM, greeting_en: " " })).toBe("en");
    expect(missingGreeting({ ...FORM, greeting_es: "" })).toBe("es");
    expect(missingGreeting(FORM)).toBeNull();
    expect(missingGreeting({ ...FORM, greeting_en: "", greeting_es: "" })).toBeNull();
  });

  it("shows a visitor their language's greeting, the other's, or none", () => {
    expect(greetingFor(FORM, "en")).toEqual({ text: "Hi!", isFallback: false });
    expect(greetingFor({ ...FORM, greeting_en: "" }, "en")).toEqual({ text: "¡Hola!", isFallback: true });
    expect(greetingFor({ ...FORM, greeting_en: "", greeting_es: "" }, "es")).toEqual({ text: null, isFallback: false });
  });
});

describe("initialsOf", () => {
  it.each([
    ["La Terraza", "LT"],
    ["  el fogón ", "EF"],
    ["Restaurante y Parrilla Los Almendros del Valle", "RV"],
    ["Askit", "A"],
    ["", ""],
  ])("%j → %j", (name, initials) => {
    expect(initialsOf(name)).toBe(initials);
  });
});

describe("saveErrorKey", () => {
  it("tells a channel the API turned down from any other failure", () => {
    expect(saveErrorKey({ code: "VALIDATION_ERROR", params: { fields: ["contact"] } })).toBe("contactInvalid");
    expect(saveErrorKey({ code: "VALIDATION_ERROR", params: { fields: ["name"] } })).toBe("failed");
    expect(saveErrorKey({ code: "UNAUTHORIZED" })).toBe("signedOut");
    expect(saveErrorKey({ code: "NETWORK_ERROR" })).toBe("failed");
  });
});

const slot = (en: string, es: string): QuestionSlot => ({ en, es });
const EMPTY_SLOT = slot("", "");
const ASKITS = [
  { en: "Do you open on Sundays?", es: "¿Abren los domingos?" },
  { en: "Can I bring my dog?", es: "¿Puedo ir con mi perro?" },
];

describe("the owner's suggested questions", () => {
  it("start as Askit's, or as the owner's in four slots", () => {
    const saved: Assistant = {
      name: null,
      greeting_en: null,
      greeting_es: null,
      contact: null,
      suggested_questions: [{ en: null, es: "¿Hay música en vivo?" }],
      replies: {
        en: { not_documented: "", off_topic: "" },
        es: { not_documented: "", off_topic: "" },
      },
    };

    expect(toForm(saved).suggestions).toEqual({
      mode: "own",
      slots: [slot("", "¿Hay música en vivo?"), EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT],
    });
    expect(toForm({ ...saved, suggested_questions: null }).suggestions.mode).toBe("askit");
  });

  it("are sent trimmed, with a missing language as null and the empty slots left out", () => {
    expect(toOwnerQuestions([slot(" Hours? ", ""), EMPTY_SLOT, slot("", "¿Música?")])).toEqual([
      { en: "Hours?", es: null },
      { en: null, es: "¿Música?" },
    ]);
  });

  it("start from Askit's when the owner writes their own on empty slots", () => {
    const empty = { mode: "askit" as const, slots: [EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT] };
    const written = { mode: "askit" as const, slots: [slot("Mine?", ""), EMPTY_SLOT, EMPTY_SLOT, EMPTY_SLOT] };

    expect(withOwnQuestions(empty, ASKITS).slots.slice(0, 2)).toEqual([
      slot("Do you open on Sundays?", "¿Abren los domingos?"),
      slot("Can I bring my dog?", "¿Puedo ir con mi perro?"),
    ]);
    expect(withOwnQuestions(written, ASKITS)).toEqual({ mode: "own", slots: written.slots });
    expect(withOwnQuestions(empty, null)).toEqual({ mode: "own", slots: empty.slots });
  });

  it("can't repeat each other once a missing language takes the other's text", () => {
    expect(questionErrors([slot("¿Horario?", ""), EMPTY_SLOT, slot("", "¿horario?")])).toEqual([
      null,
      null,
      { reason: "repeated", first: 1 },
    ]);
    expect(questionErrors([slot("Hours?", ""), slot("", "¿Horario?")])).toEqual([null, null]);
  });

  it("are as short as a pill and have no hidden characters", () => {
    expect(questionErrors([slot("a".repeat(81), ""), slot(`Hi${String.fromCodePoint(0x200b)}?`, "")])).toEqual([
      { reason: "tooLong" },
      { reason: "hiddenCharacters" },
    ]);
  });

  it("show in the preview in its language, or else the other one", () => {
    const own = { mode: "own" as const, slots: [slot("Hours?", "¿Horario?"), slot("", "¿Música?"), EMPTY_SLOT] };

    expect(previewQuestions(own, null, "en")).toEqual({ questions: ["Hours?", "¿Música?"], hasFallback: true });
    expect(previewQuestions(own, null, "es")).toEqual({ questions: ["¿Horario?", "¿Música?"], hasFallback: false });
    expect(previewQuestions({ mode: "askit", slots: [] }, ASKITS, "es").questions).toEqual([
      "¿Abren los domingos?",
      "¿Puedo ir con mi perro?",
    ]);
  });

  it("flag a question written in one language only", () => {
    expect(missingLanguage(slot("Hours?", " "))).toBe("es");
    expect(missingLanguage(slot("", "¿Horario?"))).toBe("en");
    expect(missingLanguage(slot("Hours?", "¿Horario?"))).toBeNull();
  });

  it("count as a change only when what would be sent changes", () => {
    const own = { ...FORM, suggestions: { mode: "own" as const, slots: [slot("Hours?", ""), EMPTY_SLOT] } };

    expect(isDirty({ ...own, suggestions: { mode: "own", slots: [slot(" Hours? ", "")] } }, own)).toBe(false);
    expect(isDirty({ ...own, suggestions: { ...own.suggestions, mode: "askit" } }, own)).toBe(true);
  });
});
