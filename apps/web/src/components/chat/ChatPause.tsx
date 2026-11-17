"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import type { ChatNamespace } from "./chat.types";

type ChatPauseProps = {
  namespace: ChatNamespace;
  // When questions can be sent again, already in the person's time.
  resumeTime: string;
};

// In place of the question box while the spam guard pauses a visitor's chat
// (design 2e). The chat can still be read, sources included.
export function ChatPause({ namespace, resumeTime }: ChatPauseProps) {
  const t = useTranslations(`${namespace}.pause`);
  const Icon = appIcons.paused;

  return (
    <div role="status" className="flex items-start gap-3 rounded-lg bg-control px-5 py-4">
      <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-card">
        <Icon size={18} aria-hidden />
      </span>
      <div className="flex min-w-0 flex-col gap-1">
        <p className="font-medium">{t("title")}</p>
        <p className="text-body-sm text-fg-muted">{t("detail", { time: resumeTime })}</p>
      </div>
    </div>
  );
}
