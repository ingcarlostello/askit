"use client";

import { useTranslations } from "next-intl";
import { useId, useState, type FormEvent, type Ref } from "react";
import { appIcons } from "@/components/ui";
import { QUESTION_MAX_LENGTH } from "./chat.constants";
import type { ChatNamespace } from "./chat.types";

// The question box: a 52px pill with the send button inside (design 2b).
// Nothing is sent while the last question waits for its answer.
export function ChatComposer({
  namespace,
  inputRef,
  isPending,
  onAsk,
}: {
  namespace: ChatNamespace;
  inputRef: Ref<HTMLInputElement>;
  isPending: boolean;
  onAsk: (question: string) => void;
}) {
  const t = useTranslations(`${namespace}.composer`);
  const inputId = useId();
  const [question, setQuestion] = useState("");
  const trimmed = question.trim();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!trimmed || isPending) return;
    onAsk(trimmed);
    setQuestion("");
  }

  return (
    <form onSubmit={submit} className="relative">
      <label htmlFor={inputId} className="sr-only">
        {t("label")}
      </label>
      <input
        ref={inputRef}
        id={inputId}
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        maxLength={QUESTION_MAX_LENGTH}
        placeholder={t("placeholder")}
        autoComplete="off"
        className="h-13 w-full rounded-full bg-inset pr-15 pl-5 text-body text-fg placeholder:text-fg-muted"
      />
      <button
        type="submit"
        aria-label={t("send")}
        title={t("send")}
        disabled={!trimmed || isPending}
        className="absolute right-1.5 bottom-1.5 grid size-10 cursor-pointer place-items-center rounded-full bg-inverse text-on-inverse transition-opacity duration-120 disabled:pointer-events-none disabled:opacity-40"
      >
        <appIcons.send size={18} aria-hidden />
      </button>
    </form>
  );
}
