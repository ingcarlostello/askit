import { CalendarDays, Check, ChevronLeft, Clock, Tag, Undo2 } from "lucide-react";
import { getFormatter, getTranslations } from "next-intl/server";
import { PlanPrice } from "@/components/PlanPrice";
import { buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { PRO_PLAN } from "@/lib/plan.constants";
import { DEMO_PATH } from "@/lib/site.constants";
import { BILLING_PATH } from "../billing.constants";
import type { ProPage } from "../billing.types";
import { ProCheckoutForm } from "./ProCheckoutForm";

type ProOverviewProps = { page: Extract<ProPage, { kind: "buy" | "reactivate" | "soon" }> };

// /pro (design 2g): what Pro includes and what happens next, beside the plan
// with its price, its terms and the box before Polar's checkout. Below
// desktop the plan comes first. An ended plan reactivates, without the steps.
export async function ProOverview({ page }: ProOverviewProps) {
  const t = await getTranslations("pro");
  const tPlan = await getTranslations("landing.pricing");
  const format = await getFormatter();
  const isReactivating = page.kind === "reactivate";

  const includes = [
    { label: tPlan("includes.documents", { mb: PRO_PLAN.storageMb, formats: PRO_PLAN.fileFormats }) },
    {
      label: tPlan("includes.questions", {
        count: format.number(PRO_PLAN.monthlyQuestions, { useGrouping: "always" }),
      }),
    },
    { label: tPlan("includes.widget") },
    // Uncovered questions arrive with 8.5.
    { label: tPlan("includes.uncovered"), soon: true },
    { label: tPlan("includes.languages") },
  ];
  const steps = (["pay", "setup", "documents"] as const).map((key) => ({
    key,
    title: t(`steps.${key}.title`),
    body: t(`steps.${key}.body`),
  }));
  const terms = [
    { icon: Tag, text: t("lineTaxes") },
    { icon: CalendarDays, text: t("lineMonthly") },
    { icon: Undo2, text: t("lineRefund") },
  ];
  const price = format.number(PRO_PLAN.priceMinor / 100, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "name",
  });

  return (
    <div className="flex flex-col gap-4 sm:gap-6 lg:gap-7">
      <div className="flex flex-col gap-2">
        <nav aria-label={t("breadcrumb")} className="flex items-center gap-1.5 text-caption text-fg-muted">
          <Link
            href={isReactivating ? BILLING_PATH : DEMO_PATH}
            className="inline-flex min-h-10 items-center gap-1 rounded-full hover:text-fg"
          >
            <ChevronLeft size={14} aria-hidden />
            {isReactivating ? t("crumbBilling") : t("crumbDemo")}
          </Link>
          <span aria-hidden>/</span>
          <span aria-current="page">{isReactivating ? t("crumbReactivate") : t("crumbPro")}</span>
        </nav>
        <h1 className="text-heading font-light sm:text-display">{isReactivating ? t("reTitle") : t("title")}</h1>
        <p className="max-w-160 text-body text-fg-muted">
          {isReactivating
            ? t("reLead", { date: format.dateTime(new Date(page.dataKeptUntil), { dateStyle: "long" }) })
            : t("lead")}
        </p>
      </div>

      <div className="flex flex-wrap items-start gap-4">
        <div className="flex min-w-0 grow-7 basis-130 flex-col gap-4">
          <section aria-labelledby="pro-includes" className="flex flex-col gap-4 rounded-xl bg-card p-5 shadow-card sm:p-6 lg:p-7">
            <h2 id="pro-includes" className="text-card-title">
              {t("includesTitle")}
            </h2>
            <ul className="flex flex-col gap-3 text-body">
              {includes.map((item) => (
                <li key={item.label} className="flex items-start gap-2.5">
                  <span aria-hidden className="mt-px grid size-5.5 shrink-0 place-items-center rounded-full bg-lime-pale text-black">
                    <Check size={12} strokeWidth={3} />
                  </span>
                  <span className="min-w-0">
                    {item.label}
                    {item.soon && (
                      <span className="ml-2 inline-flex h-5.5 items-center rounded-full bg-control px-2 align-[2px] text-caption">
                        {t("soonBadge")}
                      </span>
                    )}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          {!isReactivating && (
            <section aria-labelledby="pro-steps" className="flex flex-col gap-4 rounded-xl bg-card p-5 shadow-card sm:p-6 lg:p-7">
              <h2 id="pro-steps" className="text-card-title">
                {t("stepsTitle")}
              </h2>
              <ol className="flex flex-col gap-4">
                {steps.map((step, i) => (
                  <li key={step.key} className="flex items-start gap-3.5">
                    <span aria-hidden className="grid size-8 shrink-0 place-items-center rounded-full bg-control text-label font-medium">
                      {i + 1}
                    </span>
                    <span className="flex min-w-0 flex-col gap-0.5">
                      <span className="text-body font-medium">{step.title}</span>
                      <span className="text-body-sm text-fg-muted">{step.body}</span>
                    </span>
                  </li>
                ))}
              </ol>
            </section>
          )}
        </div>

        <aside
          aria-labelledby="pro-plan"
          className="order-first flex min-w-0 grow-4 basis-full flex-col gap-5 rounded-xl bg-card p-5 shadow-card sm:p-6 lg:sticky lg:top-4 lg:order-none lg:max-w-115 lg:basis-90 lg:p-7"
        >
          <div className="flex items-center justify-between gap-3">
            <h2 id="pro-plan" className="text-title">
              Pro
            </h2>
            <span className="inline-flex h-7 items-center rounded-full bg-inverse px-3 text-caption text-on-inverse">
              {t("single")}
            </span>
          </div>
          <PlanPrice perMonth={tPlan("perMonth")} label={t("priceLabel", { price })} />
          <ul className="flex flex-col gap-2.5 text-body-sm">
            {terms.map(({ icon: Icon, text }) => (
              <li key={text} className="flex items-start gap-2.5">
                <Icon size={16} aria-hidden className="mt-0.5 shrink-0 text-fg-muted" />
                {text}
              </li>
            ))}
          </ul>
          <div aria-hidden className="h-px bg-inset" />
          {page.kind === "soon" ? (
            <div role="status" className="flex flex-col gap-3.5 rounded-lg bg-control p-4">
              <div className="flex items-start gap-3">
                <span aria-hidden className="grid size-10 shrink-0 place-items-center rounded-full bg-raised">
                  <Clock size={18} />
                </span>
                <span className="flex min-w-0 flex-col gap-1">
                  <span className="text-body font-medium">{t("soonTitle")}</span>
                  <span className="text-body-sm text-fg-muted">{t("soonBody")}</span>
                </span>
              </div>
              <Link href={DEMO_PATH} className={cx(buttonStyles({ variant: "secondary", on: "inset" }), "self-start")}>
                {t("backDemo")}
              </Link>
            </div>
          ) : (
            <ProCheckoutForm />
          )}
        </aside>
      </div>
    </div>
  );
}
