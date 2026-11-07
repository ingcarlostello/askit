"use client";

import { useLocale } from "next-intl";
import { useReducer, useTransition } from "react";
import { askTestQuestionAction } from "../actions/ask-test-question.action";
import { askErrorWhenActionThrows, chatReducer, EMPTY_CHAT, sourcesView } from "../test-bot.helpers";
import type { AnswerMode } from "../test-bot.types";

type Question = { id: string; question: string; mode: AnswerMode };

// Test my bot's chat and its sources panel. A question waits for its answer
// before the next one can be sent; "New chat" forgets the conversation, which
// stays in Conversations, and empties the panel.
export function useTestChat() {
  const locale = useLocale();
  const [state, dispatch] = useReducer(chatReducer, EMPTY_CHAT);
  const [isPending, startTransition] = useTransition();

  function send({ id, question, mode }: Question, conversationId: string | null) {
    startTransition(async () => {
      try {
        const result = await askTestQuestionAction({ question, locale, conversationId, mode });
        dispatch(
          result.ok
            ? { type: "answered", id, answer: result.value }
            : { type: "failed", id, error: result.error },
        );
      } catch {
        // The action itself couldn't run: no connection, or a new deploy.
        dispatch({ type: "failed", id, error: askErrorWhenActionThrows(navigator.onLine) });
      }
    });
  }

  function ask(question: string, mode: AnswerMode) {
    const asked = { id: crypto.randomUUID(), question, mode };
    dispatch({ type: "asked", ...asked });
    send(asked, state.conversationId);
  }

  function retry(id: string) {
    const turn = state.turns.find((candidate) => candidate.id === id);
    if (turn?.status !== "failed") return;
    dispatch({ type: "retried", id });
    send(turn, state.conversationId);
  }

  function newChat() {
    if (!isPending) dispatch({ type: "reset" });
  }

  // A question's passages in the panel, with one open or none.
  function showSources(turnId: string, open: number | null) {
    dispatch({ type: "sourcesShown", turnId, open });
  }

  function togglePassage(index: number) {
    dispatch({ type: "passageToggled", index });
  }

  function closeSources() {
    dispatch({ type: "sourcesClosed" });
  }

  return {
    turns: state.turns,
    selection: state.sources,
    sources: sourcesView(state),
    isPending,
    ask,
    retry,
    newChat,
    showSources,
    togglePassage,
    closeSources,
  };
}
