"use client";

import { useLocale, useTranslations } from "next-intl";
import { formatUsdCost } from "../test-bot.helpers";
import type { CallUsage } from "../test-bot.types";

// What an answer took (design 2b): its latency, tokens (cached ones included)
// and cost, retries included. Only Test my bot shows it.
export function AnswerUsage({ usage }: { usage: CallUsage }) {
  const t = useTranslations("testBot.chat");
  const locale = useLocale();

  return (
    <p className="text-caption text-fg-muted tabular-nums">
      {t("usage", {
        seconds: usage.latency_ms / 1000,
        tokens: usage.input_tokens + usage.output_tokens,
        cost: formatUsdCost(usage.cost_micro_usd, locale),
      })}
    </p>
  );
}
