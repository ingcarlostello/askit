import { describe, expect, it } from "vitest";
import { answerFormSchema, chosenGroupSchema, stateChangeSchema, uncoveredViewSchema } from "./uncovered.schemas";

// The first message for each field the form would show.
function fieldErrors(values: { question: string; answer: string }) {
  const parsed = answerFormSchema.safeParse(values);
  if (parsed.success) return {};
  const errors: Record<string, string> = {};
  for (const issue of parsed.error.issues) errors[String(issue.path[0])] ??= issue.message;
  return errors;
}

describe("uncoveredViewSchema", () => {
  it("reads the view the URL names", () => {
    expect(uncoveredViewSchema.parse({ list: "off_topic", status: "dismissed", period: "90" })).toEqual({
      list: "off_topic",
      status: "dismissed",
      period: "90",
    });
  });

  it("takes the default for what's missing or unknown, even repeated", () => {
    expect(uncoveredViewSchema.parse({ list: "spam", status: ["open", "resolved"], period: "365" })).toEqual({
      list: "not_documented",
      status: "open",
      period: "30",
    });
  });
});

describe("chosenGroupSchema", () => {
  it("reads the group the URL opens", () => {
    expect(chosenGroupSchema.parse("0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a")).toBe("0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a");
  });

  it.each([["parking"], [["0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a"]], [undefined]])(
    "opens none for anything but one id: %j",
    (value) => {
      expect(chosenGroupSchema.parse(value)).toBeUndefined();
    },
  );
});

describe("answerFormSchema", () => {
  it("takes the question and the answer without their outer spaces", () => {
    expect(answerFormSchema.parse({ question: "  ¿Tienen parqueadero? ", answer: "\nHay uno a media cuadra.\n" })).toEqual({
      question: "¿Tienen parqueadero?",
      answer: "Hay uno a media cuadra.",
    });
  });

  it("asks for both, each with its own message", () => {
    expect(fieldErrors({ question: " ", answer: "  " })).toEqual({
      question: "questionRequired",
      answer: "answerRequired",
    });
  });

  it("keeps the question on one line and both within the API's limits", () => {
    expect(fieldErrors({ question: "¿Tienen\nparqueadero?", answer: "Sí." })).toEqual({ question: "questionInvalid" });
    expect(fieldErrors({ question: "¿".repeat(1001), answer: "a".repeat(10_001) })).toEqual({
      question: "questionTooLong",
      answer: "answerTooLong",
    });
  });
});

describe("stateChangeSchema", () => {
  it("takes a move with the list it goes to, and the other actions alone", () => {
    expect(stateChangeSchema.parse({ action: "move", kind: "off_topic" })).toEqual({ action: "move", kind: "off_topic" });
    expect(stateChangeSchema.parse({ action: "dismiss" })).toEqual({ action: "dismiss" });
  });

  it.each([[{ action: "move" }], [{ action: "move", kind: "spam" }], [{ action: "delete" }], ["dismiss"]])(
    "turns down what the API wouldn't take: %j",
    (value) => {
      expect(stateChangeSchema.safeParse(value).success).toBe(false);
    },
  );
});
