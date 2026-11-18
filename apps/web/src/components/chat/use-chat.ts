"use client";

import { useLocale } from "next-intl";
import { useReducer, useTransition } from "react";
import type { Result } from "@/lib/result.types";
import { askErrorWhenActionThrows, chatReducer, EMPTY_CHAT, sourcesView } from "./chat.helpers";
import type { AnswerMode, AskError, ChatAnswer } from "./chat.types";

// What a chat sends its server action. The action checks it again: it comes
// from the browser.
export type AskInput = {
  question: string;
  locale: string;
  conversationId: string | null;
  mode: AnswerMode;
};
export type AskQuestion<A extends ChatAnswer> = (input: AskInput) => Promise<Result<A, AskError>>;

type Question = { id: string; question: string; mode: AnswerMode };

type ChatOptions = {
  /** Whether a refusal offers its passages in the panel: not on the link (design 2e). */
  passagesOnRefusal?: boolean;
};

// A chat and its sources panel, whatever sends its questions: Test my bot, the
// demo or the link. A question waits for its answer before the next one can be
// sent; "New chat" forgets the conversation, which stays stored, and empties the panel.
export function useChat<A extends ChatAnswer>(
  askQuestion: AskQuestion<A>,
  { passagesOnRefusal }: ChatOptions = {},
) {
  const locale = useLocale();
  const [state, dispatch] = useReducer(chatReducer<A>, EMPTY_CHAT);
  const [isPending, startTransition] = useTransition();

  function send({ id, question, mode }: Question, conversationId: string | null) {
    startTransition(async () => {
      try {
        const result = await askQuestion({ question, locale, conversationId, mode });
        dispatch(
          result.ok
            ? { type: "answered", id, answer: result.value, passagesOnRefusal }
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
