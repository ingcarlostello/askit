import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  askErrorKey,
  askErrorWhenActionThrows,
  canRetry,
  chatReducer,
  closesChat,
  citedFirst,
  EMPTY_CHAT,
  isLowOnQuestions,
  quotaAfterReset,
  sendButtonColors,
  sourcesView,
  spamPauseEnd,
  unaskedSuggestions,
} from "./chat.helpers";
import type { AnswerMode, ChatAnswer, ChatPassage, ChatState } from "./chat.types";

const CONVERSATION = "7d1f6c2e-3b1a-4e5f-9c0d-2a8b6e4f1c3d";

const GARDEN: ChatPassage = {
  chunk_id: "5c1e0f2a-8b3d-4e6f-9a7b-1c2d3e4f5a6b",
  source_name: "carta.pdf",
  format: "pdf",
  location: { kind: "page", page: 2 },
  content: "Del huerto. Risotto de hongos y lasaña de berenjena.",
  relevance: 0.82,
  cited: true,
  quote: "Risotto de hongos y lasaña de berenjena.",
};

// Test my bot's answer: it says whether it was also asked without documents.
function answer(conversationId = CONVERSATION): ChatAnswer {
  return {
    conversation_id: conversationId,
    answerable: true,
    refusal_kind: null,
    answer: "Sí, risotto de hongos.",
    passages: [GARDEN, { ...GARDEN, chunk_id: "6d2f1a3b-9c4e-4f7a-8b8c-2d3e4f5a6b7c", cited: false }],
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

  it("stays on the earlier answer after a refusal, where refusals don't offer their passages", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });
    const refusal = { ...answer(), answerable: false, passages: [{ ...GARDEN, cited: false }] };

    const state = chatReducer(asked(showing, "q2"), {
      type: "answered",
      id: "q2",
      answer: refusal,
      passagesOnRefusal: false,
    });

    expect(state.sources).toEqual({ turnId: "q1", open: 0 });
  });

  it("moves on there too to an answer that cites a passage", () => {
    const showing = chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 });

    const state = chatReducer(asked(showing, "q2"), {
      type: "answered",
      id: "q2",
      answer: answer(),
      passagesOnRefusal: false,
    });

    expect(state.sources).toEqual({ turnId: "q2", open: null });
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
    const compared: ChatAnswer = { ...answer(), without_documents: { answer: "¡Claro! Pizza margarita." } };
    const answered = chatReducer(asked(EMPTY_CHAT, "q1", "side_by_side"), {
      type: "answered",
      id: "q1",
      answer: compared,
    });

    const view = sourcesView(chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 }));

    expect(view?.isCompared).toBe(true);
  });

  it("has nothing to compare in a chat that never asks without documents, like the demo", () => {
    const demo: ChatAnswer = {
      conversation_id: CONVERSATION,
      answerable: true,
      refusal_kind: null,
      answer: "Sí, risotto de hongos.",
      passages: [GARDEN],
    };
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: demo });

    const view = sourcesView(chatReducer(answered, { type: "sourcesShown", turnId: "q1", open: 0 }));

    expect(view?.isCompared).toBe(false);
  });

  it("is empty until a source is clicked", () => {
    const answered = chatReducer(asked(), { type: "answered", id: "q1", answer: answer() });

    expect(sourcesView(answered)).toBeNull();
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
  it("puts the cited passages first, keeping the search's order and each one's place", () => {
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

describe("canRetry", () => {
  it.each(["failed", "network", "conversationLost", "rateLimited"] as const)("offers to try %s again", (error) => {
    expect(canRetry(error)).toBe(true);
  });

  it.each(["signedOut", "limitReached", "unavailable", "sessionExpired", "siteNotAllowed"] as const)(
    "doesn't offer it when %s",
    (error) => {
      expect(canRetry(error)).toBe(false);
    },
  );
});

describe("closesChat", () => {
  // A visitor's chat that stopped answering, or a widget's whose session
  // expired or whose site left the list (8.3f2).
  it.each(["unavailable", "sessionExpired", "siteNotAllowed"] as const)("closes the chat for %s", (error) => {
    expect(closesChat(error)).toBe(true);
  });

  it.each(["failed", "rateLimited", "spamBlocked", "limitReached"] as const)("keeps it open for %s", (error) => {
    expect(closesChat(error)).toBe(false);
  });
});

describe("isLowOnQuestions", () => {
  it.each([
    [4, false],
    [3, true],
    [1, true],
    // None left: the limit's card, not the warning.
    [0, false],
  ])("with %d left warns: %s", (left, isLow) => {
    expect(isLowOnQuestions(left)).toBe(isLow);
  });
});

describe("quotaAfterReset", () => {
  it("gives the whole day back, until the next reset", () => {
    const atTheLimit = { questions_per_day: 10, questions_left: 0, resets_at: "2026-11-13T00:00:00Z" };

    expect(quotaAfterReset(atTheLimit)).toEqual({
      questions_per_day: 10,
      questions_left: 10,
      resets_at: "2026-11-14T00:00:00.000Z",
    });
  });

  it("crosses into the next month", () => {
    const lastDay = { questions_per_day: 10, questions_left: 3, resets_at: "2026-11-30T00:00:00Z" };

    expect(quotaAfterReset(lastDay).resets_at).toBe("2026-12-01T00:00:00.000Z");
  });
});

describe("spamPauseEnd", () => {
  it("is when the spam guard opens the chat again", () => {
    const error = { code: "SPAM_BLOCKED", params: { blocked_until: "2026-11-14T20:40:00Z" } };

    expect(spamPauseEnd(error)).toBe("2026-11-14T20:40:00Z");
  });

  it.each([
    ["another error", { code: "RATE_LIMITED", params: { retry_after_seconds: 60 } }],
    ["a pause without its time", { code: "SPAM_BLOCKED" }],
    ["a time that isn't one", { code: "SPAM_BLOCKED", params: { blocked_until: "soon" } }],
  ])("is null for %s", (_case, error) => {
    expect(spamPauseEnd(error)).toBeNull();
  });
});

function messagesOf(locale: string) {
  return JSON.parse(readFileSync(new URL(`../../../messages/${locale}.json`, import.meta.url), "utf8"));
}

describe("the daily quota's texts", () => {
  // ChatQuota reads the same keys under each chat's namespace.
  it.each(["en", "es"])("has every key the counter and the limit card read in %s", (locale) => {
    for (const namespace of ["demo", "testBot"]) {
      expect(Object.keys(messagesOf(locale)[namespace].quota)).toEqual(
        expect.arrayContaining(["left", "low", "limitTitle", "limitDetail", "limitDetailNoAnswers", "limitAction"]),
      );
    }
  });
});

describe("the spam pause's texts", () => {
  // ChatPause and the "not sent" caption read them under each chat the spam
  // guard watches: the demo's, until the link's (8.2f).
  it.each(["en", "es"])("has what the pause card and the caption read in %s", (locale) => {
    const { demo, link } = messagesOf(locale);

    for (const key of ["pause.title", "pause.detail", "chat.notSent"]) {
      expect(demo).toHaveProperty(key);
      expect(link).toHaveProperty(key);
    }
    // Only the link stops answering mid-chat.
    expect(link).toHaveProperty("chat.noAnswer");
  });
});

describe("sendButtonColors", () => {
  it("keeps the dark button on Askit's own chats", () => {
    expect(sendButtonColors(undefined)).toEqual({ className: "bg-inverse text-on-inverse" });
  });

  it("puts a business's color on its visitors' button, with the icon that reads best", () => {
    expect(sendButtonColors("#c7f33c")).toEqual({
      className: "bg-business text-black",
      style: { "--business-color": "#c7f33c" },
    });
    expect(sendButtonColors("#b5502b")).toEqual({
      className: "bg-business text-white",
      style: { "--business-color": "#b5502b" },
    });
  });

  // It goes into a style attribute: anything else never gets there.
  it("keeps the token's own lime for a value that isn't #rrggbb", () => {
    expect(sendButtonColors("red; background: url(x)")).toEqual({ className: "bg-business text-black" });
  });
});
