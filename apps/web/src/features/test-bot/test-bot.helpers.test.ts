import { describe, expect, it } from "vitest";
import {
  askErrorKey,
  askErrorWhenActionThrows,
  chatReducer,
  citedFirst,
  EMPTY_CHAT,
  formatUsdCost,
  sourcesView,
  unaskedSuggestions,
} from "./test-bot.helpers";
import type { AnswerMode, ChatState, Passage, TestAnswer } from "./test-bot.types";

const CONVERSATION = "7d1f6c2e-3b1a-4e5f-9c0d-2a8b6e4f1c3d";

const GARDEN: Passage = {
  chunk_id: "5c1e0f2a-8b3d-4e6f-9a7b-1c2d3e4f5a6b",
  document_id: "9e8d7c6b-5a4f-4e3d-8c2b-1a0f9e8d7c6b",
  source_name: "carta.pdf",
  format: "pdf",
  location: { kind: "page", page: 2 },
  content: "Del huerto. Risotto de hongos y lasaña de berenjena.",
  relevance: 0.82,
  cited: true,
  quote: "Risotto de hongos y lasaña de berenjena.",
};

function answer(conversationId = CONVERSATION): TestAnswer {
  return {
    conversation_id: conversationId,
    message_id: "0b6f2f0e-6c1d-4a8b-9a51-7f4c3d2e1b0a",
    answerable: true,
    refusal_kind: null,
    answer: "Sí, risotto de hongos.",
    language: "es",
    passages: [GARDEN, { ...GARDEN, chunk_id: "6d2f1a3b-9c4e-4f7a-8b8c-2d3e4f5a6b7c", cited: false }],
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

function asked(state: ChatState = EMPTY_CHAT, id = "q1", mode: AnswerMode = "documents") {
  return chatReducer(state, { type: "asked", id, question: "¿Tienen opciones vegetarianas?", mode });
}

describe("chatReducer", () => {
  it("adds a question waiting for its answer", () => {
    expect(asked().turns).toEqual([
      { id: "q1", question: "¿Tienen opciones vegetarianas?", mode: "documents", status: "pending" },
    ]);
  });

  it("remembers how each question was asked, so trying it again asks the same way", () => {
    const failed = chatReducer(asked(EMPTY_CHAT, "q1", "side_by_side"), {
      type: "failed",
      id: "q1",
      error: "failed",
    });

    const retried = chatReducer(failed, { type: "retried", id: "q1" });
    const answered = chatReducer(retried, { type: "answered", id: "q1", answer: answer() });

    expect([failed, retried, answered].map((state) => state.turns[0].mode)).toEqual([
      "side_by_side",
      "side_by_side",
      "side_by_side",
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
      mode: "documents",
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
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    expect(chatReducer(showing, { type: "reset" })).toEqual(EMPTY_CHAT);
  });
});

describe("the sources in chatReducer", () => {
  const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

  it("shows a question's passages with the clicked source open", () => {
    const state = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    expect(state.sources).toEqual({ turnId: "q1", open: 0 });
  });

  it("keeps showing them while another question waits for its answer", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    expect(asked(showing, "q2").sources).toEqual({ turnId: "q1", open: 0 });
  });

  it("moves on to a new answer, with nothing open", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    const state = chatReducer(asked(showing, "q2"), { type: "answered", id: "q2", answer: answer() });

    expect(state.sources).toEqual({ turnId: "q2", open: null });
  });

  it("stays empty after a new answer if nothing was shown", () => {
    const state = chatReducer(asked(answered, "q2"), { type: "answered", id: "q2", answer: answer() });

    expect(state.sources).toBeNull();
  });

  it("opens one passage at a time, and closes the open one when it's clicked again", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: null });

    const second = chatReducer(showing, { type: "passageToggled", index: 1 });
    const none = chatReducer(second, { type: "passageToggled", index: 1 });

    expect(second.sources).toEqual({ turnId: "q1", open: 1 });
    expect(none.sources).toEqual({ turnId: "q1", open: null });
  });

  it("forgets the sources when the sheet closes", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    expect(chatReducer(showing, { type: "sourcesClosed" }).sources).toBeNull();
  });
});

describe("sourcesView", () => {
  it("has the question, the passages found and the open one", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    const view = sourcesView(chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 1 }));

    expect(view).toEqual({
      question: "¿Tienen opciones vegetarianas?",
      answerable: true,
      isCompared: false,
      passages: answer().passages,
      open: 1,
    });
  });

  it("knows when the question was also answered without documents", () => {
    const compared: TestAnswer = {
      ...answer(),
      without_documents: { answer: "¡Claro! Pizza margarita.", usage: answer().usage },
    };
    const answered = chatReducer(asked(EMPTY_CHAT, "q1", "side_by_side"), {
      type: "answered",
      id: "q1",
      answer: compared,
    });

    const view = sourcesView(chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 }));

    expect(view?.isCompared).toBe(true);
  });

  it("is empty until a source is clicked", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    expect(sourcesView(answered)).toBeNull();
  });
});

describe("formatUsdCost", () => {
  // Intl separates the amount and the code with a no-break space.
  const format = (microUsd: number, locale: string) =>
    formatUsdCost(microUsd, locale).replaceAll(" ", " ");

  it.each([
    ["en", 139, "USD 0.00014"],
    ["es", 139, "0,00014 USD"],
    ["en", 1284, "USD 0.0013"],
    // Always two digits, so costs side by side compare at a glance.
    ["es", 40, "0,000040 USD"],
    ["en", 100, "USD 0.00010"],
    ["es", 2_500_000, "2,5 USD"],
    // No model call: nothing to compare, so just zero.
    ["en", 0, "USD 0"],
  ])("writes a cost in %s: %d micro-USD is %s", (locale, microUsd, expected) => {
    expect(format(microUsd, locale)).toBe(expected);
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

describe("citedFirst", () => {
  it("puts the cited passages first, keeping relevance order and each one's place", () => {
    const found = [
      { ...GARDEN, chunk_id: "a", relevance: 0.61, cited: false },
      { ...GARDEN, chunk_id: "b", relevance: 0.58, cited: true },
      { ...GARDEN, chunk_id: "c", relevance: 0.5, cited: false },
      { ...GARDEN, chunk_id: "d", relevance: 0.4, cited: true },
    ];

    expect(citedFirst(found).map(({ passage, index }) => [passage.chunk_id, index])).toEqual([
      ["b", 1],
      ["d", 3],
      ["a", 0],
      ["c", 2],
    ]);
  });
});

describe("unaskedSuggestions", () => {
  const SUGGESTIONS = ["¿Abren los domingos?", "¿Tienen opciones vegetarianas?", "¿Puedo ir con mi perro?"];

  it("keeps them all, in their order, before the first question", () => {
    expect(unaskedSuggestions(SUGGESTIONS, [])).toEqual(SUGGESTIONS);
  });

  it("drops one this chat already asked, from when it's sent, even if it fails", () => {
    const pending = asked();
    const failed = chatReducer(pending, { type: "failed", id: "q1", error: "failed" });
    const rest = ["¿Abren los domingos?", "¿Puedo ir con mi perro?"];

    expect(unaskedSuggestions(SUGGESTIONS, pending.turns)).toEqual(rest);
    expect(unaskedSuggestions(SUGGESTIONS, failed.turns)).toEqual(rest);
  });

  it("gives them all back after New chat", () => {
    const reset = chatReducer(asked(), { type: "reset" });

    expect(unaskedSuggestions(SUGGESTIONS, reset.turns)).toEqual(SUGGESTIONS);
  });
});

describe("askErrorWhenActionThrows", () => {
  it("blames the connection when the browser is offline", () => {
    expect(askErrorWhenActionThrows(false)).toBe("network");
  });

  it("takes the blame when the browser is online", () => {
    expect(askErrorWhenActionThrows(true)).toBe("failed");
  });
});
