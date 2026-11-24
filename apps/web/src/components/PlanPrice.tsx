import { useLocale } from "next-intl";
import { cx } from "@/lib/cx";
import { PRO_PLAN } from "@/lib/plan.constants";

// The Pro price, big, with the currency code small beside it in each locale's
// order: "19,99 USD" in Spanish, "USD 19.99" in English. The landing's pricing
// and /pro show it (designs 1 and 2g).
export function PlanPrice({ perMonth, label, className }: { perMonth: string; label?: string; className?: string }) {
  const locale = useLocale();
  const parts = new Intl.NumberFormat(locale, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "code",
  }).formatToParts(PRO_PLAN.priceMinor / 100);

  return (
    <p aria-label={label} className={cx("text-kpi-hero tabular-nums", className)}>
      {parts.map((part, i) =>
        part.type === "currency" ? (
          <span key={i} aria-hidden={label ? true : undefined} className="text-[0.32em] tracking-normal">
            {part.value}
          </span>
        ) : (
          <span key={i} aria-hidden={label ? true : undefined}>
            {part.value}
          </span>
        ),
      )}
      <span aria-hidden={label ? true : undefined} className="ml-1.5 text-[0.32em] tracking-normal">
        {perMonth}
      </span>
    </p>
  );
}
