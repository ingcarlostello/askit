"use client";

import { useTranslations } from "next-intl";
import { useId, useState, type FormEvent, type Ref } from "react";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { QUESTION_MAX_LENGTH } from "./chat.constants";
import { sendButtonColors } from "./chat.helpers";
import type { ChatNamespace, ChatTextValues } from "./chat.types";

// The question box: a 52px pill with the send button inside (design 2b).
// Nothing is sent while the last question waits for its answer.
export function ChatComposer({
  namespace,
  values,
  inputRef,
  isPending,
  onAsk,
  businessColor,
}: {
  namespace: ChatNamespace;
  values?: ChatTextValues;
  inputRef: Ref<HTMLInputElement>;
  isPending: boolean;
  onAsk: (question: string) => void;
  /** A business's chat for its visitors: its color, "#rrggbb", on the send button. */
  businessColor?: string;
}) {
  const t = useTranslations(`${namespace}.composer`);
  const inputId = useId();
  const [question, setQuestion] = useState("");
  const trimmed = question.trim();
  const send = sendButtonColors(businessColor);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!trimmed || isPending) return;
    onAsk(trimmed);
    setQuestion("");
  }

  return (
    <form onSubmit={submit} className="relative">
      <label htmlFor={inputId} className="sr-only">
        {t("label", values)}
      </label>
      <input
        ref={inputRef}
        id={inputId}
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        maxLength={QUESTION_MAX_LENGTH}
        placeholder={t("placeholder", values)}
        autoComplete="off"
        className="h-13 w-full rounded-full bg-inset pr-15 pl-5 text-body text-fg placeholder:text-fg-muted"
      />
      <button
        type="submit"
        aria-label={t("send", values)}
        title={t("send", values)}
        disabled={!trimmed || isPending}
        style={send.style}
        className={cx(
          "absolute right-1.5 bottom-1.5 grid size-10 cursor-pointer place-items-center rounded-full transition-opacity duration-120 disabled:pointer-events-none disabled:opacity-40",
          send.className,
        )}
      >
        <appIcons.send size={18} aria-hidden />
      </button>
    </form>
  );
}
