"use client";

import { useTranslations } from "next-intl";
import { ChatNoticeCard } from "./ChatNoticeCard";
import type { ChatNamespace } from "./chat.types";

type ChatPauseProps = {
  namespace: ChatNamespace;
  // When questions can be sent again, already in the person's time.
  resumeTime: string;
};

// While the spam guard pauses a visitor's chat (design 2e): until when.
export function ChatPause({ namespace, resumeTime }: ChatPauseProps) {
  const t = useTranslations(`${namespace}.pause`);

  return <ChatNoticeCard icon="paused" title={t("title")} detail={t("detail", { time: resumeTime })} />;
}
