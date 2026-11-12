import { ArrowUpRight, Check } from "lucide-react";
import { useFormatter, useLocale, useTranslations } from "next-intl";
import { buttonStyles } from "@/components/ui/Button";
import type { LandingMode } from "@/lib/env";
import { PRO_PLAN } from "@/lib/plan.constants";
import { SECTION_IDS } from "../landing.constants";
import { ctaHref } from "../landing.helpers";
import { SectionHeading } from "./SectionHeading";

// Big number with the currency code small beside it, in each locale's order:
// "19,99 USD" in Spanish, "USD 19.99" in English.
function Price() {
  const locale = useLocale();
  const t = useTranslations("landing.pricing");
  const parts = new Intl.NumberFormat(locale, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "code",
  }).formatToParts(PRO_PLAN.priceMinor / 100);

  return (
    <p className="text-kpi-hero tabular-nums">
      {parts.map((part, i) =>
        part.type === "currency" ? (
          <span key={i} className="text-[0.32em] tracking-normal">
            {part.value}
          </span>
        ) : (
          <span key={i}>{part.value}</span>
        ),
      )}
      <span className="ml-1.5 text-[0.32em] tracking-normal">{t("perMonth")}</span>
    </p>
  );
}

export function Pricing({ mode }: { mode: LandingMode }) {
  const t = useTranslations("landing.pricing");
  const locale = useLocale();
  const format = useFormatter();
  const includes = [
    t("includes.documents", { mb: PRO_PLAN.storageMb, formats: PRO_PLAN.fileFormats }),
    t("includes.questions", { count: format.number(PRO_PLAN.monthlyQuestions, { useGrouping: "always" }) }),
    t("includes.widget"),
    t("includes.uncovered"),
    t("includes.languages"),
  ];

  return (
    <section id={SECTION_IDS.pricing} aria-labelledby="pricing-title" className="scroll-mt-4 pb-24">
      <div className="flex flex-wrap items-center gap-8">
        <div className="reveal min-w-0 flex-[1_1_380px]">
          <SectionHeading
            id="pricing-title"
            eyebrow={t("eyebrow")}
            title={t(`title.${mode}`)}
            text={t(`text.${mode}`, { perDay: PRO_PLAN.demoQuestionsPerDay })}
            align="start"
          />
        </div>
        <div className="reveal flex min-w-0 flex-[1_1_380px] flex-col gap-5 rounded-2xl bg-card p-7">
          <div className="flex items-center justify-between gap-3">
            <h3 className="text-title">Pro</h3>
            <span className="inline-flex h-7 items-center rounded-full bg-ink px-3 text-caption text-on-inverse">
              {t("single")}
            </span>
          </div>
          <Price />
          <ul className="flex flex-col gap-3 text-body">
            {includes.map((item) => (
              <li key={item} className="flex items-start gap-2.5">
                <span aria-hidden className="mt-px grid size-5.5 shrink-0 place-items-center rounded-full bg-lime-pale text-black">
                  <Check size={12} strokeWidth={3} />
                </span>
                {item}
              </li>
            ))}
          </ul>
          <a href={ctaHref(mode, locale)} className={buttonStyles({ ink: true, size: "lg" })}>
            {t(`cta.${mode}`)}
            <ArrowUpRight size={16} aria-hidden />
          </a>
          <p className="text-label text-fg-muted">{t("billing")}</p>
        </div>
      </div>
    </section>
  );
}
