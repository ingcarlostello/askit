import { describe, expect, it } from "vitest";
import {
  contactError,
  greetingFor,
  hasHiddenCharacters,
  initialsOf,
  isDirty,
  isPhoneNumber,
  missingGreeting,
  normalizeText,
  saveErrorKey,
  withContactKind,
} from "./assistant.helpers";
import type { AssistantForm } from "./assistant.types";

const char = (codePoint: number) => String.fromCodePoint(codePoint);
const CHEF = `${char(0x1f468)}${char(0x200d)}${char(0x1f373)}`;

const FORM: AssistantForm = {
  name: "La Terraza",
  greeting_en: "Hi!",
  greeting_es: "¡Hola!",
  contact: { kind: "whatsapp", value: "+57 300 000 0000" },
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
