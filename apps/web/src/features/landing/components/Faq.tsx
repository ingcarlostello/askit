import { Plus } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import type { LandingMode } from "@/lib/env";
import { PRO_PLAN } from "@/lib/plan.constants";
import { FAQ_ITEMS, SECTION_IDS } from "../landing.constants";
import { SectionHeading } from "./SectionHeading";

export function Faq({ mode }: { mode: LandingMode }) {
  const t = useTranslations("landing.faq");
  const format = useFormatter();
  const values = {
    mb: PRO_PLAN.storageMb,
    perDay: PRO_PLAN.demoQuestionsPerDay,
    price: format.number(PRO_PLAN.priceMinor / 100, {
      style: "currency",
      currency: PRO_PLAN.currency,
      currencyDisplay: "code",
    }),
  };

  return (
    <section
      id={SECTION_IDS.faq}
      aria-labelledby="faq-title"
      className="mx-auto flex max-w-205 scroll-mt-4 flex-col gap-7 pb-24"
    >
      <div className="reveal">
        <SectionHeading id="faq-title" eyebrow={t("eyebrow")} title={t("title")} />
      </div>
      <div className="flex flex-col gap-2.5">
        {FAQ_ITEMS[mode].map((item, i) => (
          <details key={item} open={i === 0} className="smooth-details group reveal rounded-xl bg-card px-6 py-5">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-4 rounded-md text-[17px] leading-6 [&::-webkit-details-marker]:hidden">
              {t(`items.${item}.question`)}
              <span
                aria-hidden
                className="grid size-8 shrink-0 place-items-center rounded-full bg-control transition-transform duration-300 ease-out group-open:rotate-45"
              >
                <Plus size={16} />
              </span>
            </summary>
            <p className="pt-3.5 text-body text-fg-muted">
              {t(`items.${item}.answer`, values)}
            </p>
          </details>
        ))}
      </div>
    </section>
  );
}
