import { describe, expect, it } from "vitest";
import { deleteDocumentSchema, pasteTextSchema } from "./documents.schemas";

// The first message per field, the one the form shows.
function firstErrors(input: { title: string; text: string }) {
  const result = pasteTextSchema.safeParse(input);
  if (result.success) return {};
  const errors: Record<string, string> = {};
  for (const issue of result.error.issues) errors[String(issue.path[0])] ??= issue.message;
  return errors;
}

const VALID = { title: "Horario de festivos", text: "¿Abren el 24 de diciembre?\nSí, de 12:00 a 18:00." };

describe("pasteTextSchema", () => {
  it("accepts a title and a text, without the spaces around them", () => {
    const result = pasteTextSchema.safeParse({ title: "  Preguntas  ", text: "\n Sí. \n" });

    expect(result.success && result.data).toEqual({ title: "Preguntas", text: "Sí." });
  });

  it.each([
    ["a blank title", { ...VALID, title: "   " }, { title: "titleRequired" }],
    ["a title of 121 characters", { ...VALID, title: "a".repeat(121) }, { title: "titleTooLong" }],
    ["a title with a line break", { ...VALID, title: "Horarios\nde verano" }, { title: "titleInvalid" }],
    ["a blank text", { ...VALID, text: " \n " }, { text: "textRequired" }],
    ["a text of 200,001 characters", { ...VALID, text: "a".repeat(200_001) }, { text: "textTooLong" }],
    ["an empty form", { title: "", text: "" }, { title: "titleRequired", text: "textRequired" }],
  ])("turns down %s", (_name, input, expected) => {
    expect(firstErrors(input)).toEqual(expected);
  });

  it("takes the longest title and text the API accepts", () => {
    expect(firstErrors({ title: "a".repeat(120), text: "a".repeat(200_000) })).toEqual({});
  });
});

describe("deleteDocumentSchema", () => {
  it.each([
    ["0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a", true],
    ["not-an-id", false],
    ["", false],
  ])("%j is valid: %s", (documentId, expected) => {
    expect(deleteDocumentSchema.safeParse({ documentId }).success).toBe(expected);
  });
});
