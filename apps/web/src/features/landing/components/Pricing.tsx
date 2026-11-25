import { ArrowUpRight, Check } from "lucide-react";
import { useFormatter, useLocale, useTranslations } from "next-intl";
import { PlanPrice } from "@/components/PlanPrice";
import { buttonStyles } from "@/components/ui/Button";
import type { LandingMode } from "@/lib/env";
import { PRO_PLAN } from "@/lib/plan.constants";
import { SECTION_IDS } from "../landing.constants";
import { ctaHref, proHref } from "../landing.helpers";
import { SectionHeading } from "./SectionHeading";

export function Pricing({ mode }: { mode: LandingMode }) {
  const t = useTranslations("landing.pricing");
  const locale = useLocale();
  const format = useFormatter();
  const isPro = mode === "pro";
  const includes = [
    { label: t("includes.documents", { mb: PRO_PLAN.storageMb, formats: PRO_PLAN.fileFormats }) },
    { label: t("includes.questions", { count: format.number(PRO_PLAN.monthlyQuestions, { useGrouping: "always" }) }) },
    { label: t("includes.widget") },
    // Once it can be bought, uncovered questions say they arrive with 8.5.
    { label: t("includes.uncovered"), isSoon: isPro },
    { label: t("includes.languages") },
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
          <PlanPrice perMonth={t("perMonth")} />
          <ul className="flex flex-col gap-3 text-body">
            {includes.map(({ label, isSoon }) => (
              <li key={label} className="flex items-start gap-2.5">
                <span aria-hidden className="mt-px grid size-5.5 shrink-0 place-items-center rounded-full bg-lime-pale text-black">
                  <Check size={12} strokeWidth={3} />
                </span>
                <span className="min-w-0">
                  {label}
                  {isSoon && (
                    <span className="ml-2 inline-flex h-5.5 items-center rounded-full bg-control px-2 align-[2px] text-caption">
                      {t("soon")}
                    </span>
                  )}
                </span>
              </li>
            ))}
          </ul>
          <a href={isPro ? proHref(locale) : ctaHref(mode, locale)} className={buttonStyles({ ink: true, size: "lg" })}>
            {t(`cta.${mode}`)}
            <ArrowUpRight size={16} aria-hidden />
          </a>
          {isPro && (
            <a href={ctaHref(mode, locale)} className="-mt-2 self-center text-body-sm underline underline-offset-2 hover:text-fg-muted">
              {t("orDemo")}
            </a>
          )}
          <p className="text-label text-fg-muted">{isPro ? t("billingPro") : t("billing")}</p>
        </div>
      </div>
    </section>
  );
}
