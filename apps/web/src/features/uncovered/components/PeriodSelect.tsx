"use client";

import { useTranslations } from "next-intl";
import { Select } from "@/components/ui";
import { useRouter } from "@/i18n/navigation";
import { PERIODS } from "../uncovered.constants";
import { viewHref } from "../uncovered.helpers";
import { uncoveredViewSchema } from "../uncovered.schemas";
import type { UncoveredView } from "../uncovered.types";

// The period, 7, 30 or 90 days (design 2h), kept in the URL with the rest of
// the view (rules, 11). Changing it loads the section again.
export function PeriodSelect({ view }: { view: UncoveredView }) {
  const t = useTranslations("uncovered.period");
  const router = useRouter();

  return (
    <Select
      label={t("label")}
      value={view.period}
      onChange={(event) => {
        const next = uncoveredViewSchema.parse({ ...view, period: event.target.value });
        router.replace(viewHref(next), { scroll: false });
      }}
      className="w-full sm:w-60"
    >
      {PERIODS.map((period) => (
        <option key={period} value={period}>
          {t("days", { days: Number(period) })}
        </option>
      ))}
    </Select>
  );
}
