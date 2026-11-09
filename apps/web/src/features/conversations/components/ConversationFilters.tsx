"use client";

import { useTranslations } from "next-intl";
import { SegmentedControl, Select } from "@/components/ui";
import { useRouter } from "@/i18n/navigation";
import { ANSWER_FILTER_LABELS, ANSWER_FILTERS, CONVERSATION_CHANNELS } from "../conversations.constants";
import { filtersQuery } from "../conversations.helpers";
import { conversationFiltersSchema } from "../conversations.schemas";
import type { ConversationFilters as Filters } from "../conversations.types";

// The option for every conversation: no filter in the URL.
const ALL = "all";

// The channel and answer filters (design 2b), kept in the URL so the list can
// be shared and survives a reload (rules, 11). Changing one loads it again.
export function ConversationFilters({ filters }: { filters: Filters }) {
  const t = useTranslations("conversations.filters");
  const router = useRouter();

  function apply(change: Record<string, string>) {
    const next = conversationFiltersSchema.parse({ ...filters, ...change });
    router.replace({ pathname: "/conversations", query: filtersQuery(next) }, { scroll: false });
  }

  return (
    <div className="flex flex-col gap-3">
      <Select
        label={t("channel")}
        value={filters.channel ?? ALL}
        onChange={(event) => apply({ channel: event.target.value })}
      >
        <option value={ALL}>{t("channels.all")}</option>
        {CONVERSATION_CHANNELS.map((channel) => (
          <option key={channel} value={channel}>
            {t(`channels.${channel}`)}
          </option>
        ))}
      </Select>
      {/* Wraps on a phone, as in the design: "No está en los documentos" is long. */}
      <SegmentedControl
        className="flex-wrap"
        label={t("answer")}
        options={[
          { value: ALL, label: t("answers.all") },
          ...ANSWER_FILTERS.map((answer) => ({
            value: answer,
            label: t(`answers.${ANSWER_FILTER_LABELS[answer]}`),
          })),
        ]}
        value={filters.answer ?? ALL}
        onValueChange={(answer) => apply({ answer })}
      />
    </div>
  );
}
