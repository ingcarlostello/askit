"use client";

import { useTranslations } from "next-intl";
import { useRef } from "react";
import { appIcons, IconButton } from "@/components/ui";
import { VisitorChat } from "@/components/visitor/VisitorChat";
import { askWidgetQuestionAction } from "../actions/ask-widget-question.action";
import { useLoaderMessages } from "../hooks/use-loader-messages";
import type { WidgetPage } from "../widget.types";

type WidgetChatProps = {
  widgetKey: string;
  // The site the window opened on, which src/proxy.ts checked.
  site: string;
  page: WidgetPage;
};

// A business's widget in its window (design 2f): the visitors' chat, asking
// with the window's embed token, which stays in this page's memory (ADR 0009).
// Its loader hears when it's ready, when the visitor closes it and when a
// reply arrives; when the loader opens it again, the question box takes the focus.
export function WidgetChat({ widgetKey, site, page }: WidgetChatProps) {
  const t = useTranslations("link");
  const composerRef = useRef<HTMLInputElement>(null);
  const loader = useLoaderMessages(site, () => composerRef.current?.focus());

  return (
    <VisitorChat
      page={page}
      ask={(question) => askWidgetQuestionAction({ ...question, key: widgetKey, embedToken: page.embed_token })}
      frame={{
        closeButton: (
          <IconButton icon={appIcons.close} label={t("closeChat")} size={44} onClick={loader.close} />
        ),
        composerRef,
        onReply: loader.reply,
      }}
    />
  );
}
