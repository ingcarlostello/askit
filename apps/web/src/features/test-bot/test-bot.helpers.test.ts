import { describe, expect, it } from "vitest";
import { askErrorKey, chatReducer, EMPTY_CHAT, locationLabel } from "./test-bot.helpers";
import type { ChatState, TestAnswer } from "./test-bot.types";

const CONVERSATION = "7d1f6c2e-3b1a-4e5f-9c0d-2a8b6e4f1c3d";

function answer(conversationId = CONVERSATION): TestAnswer {
  return {
    conversation_id: conversationId,
    message_id: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a",
    answerable: true,
    answer: "Sí, risotto de hongos.",
    language: "es",
    passages: [],
    usage: {
      model: "deepseek-flash",
      input_tokens: 660,
      cached_input_tokens: 0,
      output_tokens: 140,
      cost_micro_usd: 370,
      latency_ms: 2300,
    },
    without_documents: null,
  };
}

function asked(state: ChatState = EMPTY_CHAT, id = "q1") {
  return chatReducer(state, { type: "asked", id, question: "¿Tienen opciones vegetarianas?" });
}

describe("chatReducer", () => {
  it("adds a question waiting for its answer", () => {
    expect(asked().turns).toEqual([
      { id: "q1", question: "¿Tienen opciones vegetarianas?", status: "pending" },
    ]);
  });

  it("keeps the answer and the conversation the next question continues", () => {
    const state = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    expect(state.conversationId).toBe(CONVERSATION);
    expect(state.turns[0]).toMatchObject({ id: "q1", status: "answered" });
  });

  it("marks a failed question and keeps the conversation", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    const state = chatReducer(asked(answered, "q2"), { type: "failed", id: "q2", error: "failed" });

    expect(state.conversationId).toBe(CONVERSATION);
    expect(state.turns[1]).toEqual({
      id: "q2",
      question: "¿Tienen opciones vegetarianas?",
      status: "failed",
      error: "failed",
    });
  });

  it("forgets a conversation that's gone, so trying again starts a new one", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    const state = chatReducer(asked(answered, "q2"), {
      type: "failed",
      id: "q2",
      error: "conversationLost",
    });

    expect(state.conversationId).toBeNull();
  });

  it("puts a retried question back to waiting, leaving the others alone", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });
    const failed = chatReducer(asked(answered, "q2"), { type: "failed", id: "q2", error: "failed" });

    const state = chatReducer(failed, { type: "retried", id: "q2" });

    expect(state.turns.map((turn) => turn.status)).toEqual(["answered", "pending"]);
  });

  it("starts over with a new chat", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    expect(chatReducer(answered, { type: "reset" })).toEqual(EMPTY_CHAT);
  });
});

describe("locationLabel", () => {
  it.each([
    [{ kind: "page", page: 2 } as const, { key: "page", values: { page: 2 } }],
    [{ kind: "slide", slide: 3 } as const, { key: "slide", values: { slide: 3 } }],
    [{ kind: "row", sheet: "Platos", row: 14 } as const, { key: "sheetRow", values: { sheet: "Platos", row: 14 } }],
    [{ kind: "row", sheet: null, row: 7 } as const, { key: "row", values: { row: 7 } }],
    [{ kind: "section", section: "Del huerto" } as const, { key: "section", values: { section: "Del huerto" } }],
  ])("names where %j is", (location, expected) => {
    expect(locationLabel(location)).toEqual(expected);
  });

  it("has nothing to add for a whole document", () => {
    expect(locationLabel({ kind: "document" })).toBeNull();
  });
});

describe("askErrorKey", () => {
  it.each([
    ["UNAUTHORIZED", "signedOut"],
    ["CONVERSATION_NOT_FOUND", "conversationLost"],
    ["NETWORK_ERROR", "failed"],
    ["INTERNAL_ERROR", "failed"],
  ])("turns %s into %s", (code, key) => {
    expect(askErrorKey(code)).toBe(key);
  });
});
