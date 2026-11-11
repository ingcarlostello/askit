"use client";

import { useTranslations } from "next-intl";
import { use } from "react";
import { appIcons, Skeleton, SuggestedQuestions } from "@/components/ui";
import { cx } from "@/lib/cx";
import { unaskedSuggestions } from "./chat.helpers";
import type { ChatNamespace, ChatTurn } from "./chat.types";

type Layout = "wrap" | "row";

// The questions a chat suggests (designs 2b and 2c): in the chat's first use,
// wrapped under its welcome; then in a row above the question box. A click
// asks one. Test my bot's come after the chat, from the request its page
// started; the demo's are fixed. Nothing shows when there are none.
export function ChatSuggestions({
  namespace,
  suggestions,
  turns,
  layout,
  isPending,
  onAsk,
}: {
  namespace: ChatNamespace;
  suggestions: readonly string[] | Promise<string[]>;
  turns: readonly ChatTurn[];
  layout: Layout;
  isPending: boolean;
  onAsk: (question: string) => void;
}) {
  const t = useTranslations(`${namespace}.suggestions`);
  const all = suggestions instanceof Promise ? use(suggestions) : suggestions;
  const questions = unaskedSuggestions(all, turns);
  if (questions.length === 0) return null;

  return (
    <div className={cx("flex flex-col gap-2.5", layout === "wrap" && "mt-2 items-center")}>
      <p className="flex items-center gap-1.5 text-caption text-fg-muted">
        <appIcons.test size={14} aria-hidden />
        {t("from")}
      </p>
      <SuggestedQuestions
        label={t("label")}
        questions={questions}
        layout={layout}
        disabled={isPending}
        onAsk={onAsk}
      />
    </div>
  );
}

// While the first use waits for them: three pills, hidden from screen readers.
export function ChatSuggestionsSkeleton() {
  return (
    <div aria-hidden className="mt-2 flex flex-wrap justify-center gap-2">
      <Skeleton className="h-11 w-44" />
      <Skeleton className="h-11 w-52" />
      <Skeleton className="h-11 w-40" />
    </div>
  );
}
