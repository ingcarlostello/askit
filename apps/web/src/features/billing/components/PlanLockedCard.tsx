import { getFormatter, getTranslations } from "next-intl/server";
import { appIcons, buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { BILLING_PATH } from "../billing.constants";

// In place of a section once only Billing is open (design 2g): the plan
// ended, and until when its data is kept; or, without a date, the renewal
// couldn't be charged. Either way, Billing.
export async function PlanLockedCard({ dataKeptUntil }: { dataKeptUntil: string | null }) {
  const [t, format, timeZone] = await Promise.all([
    getTranslations("billing.locked"),
    getFormatter(),
    getOwnerTimeZone(),
  ]);
  const date = dataKeptUntil && format.dateTime(new Date(dataKeptUntil), { dateStyle: "long", timeZone });

  return (
    <section
      aria-labelledby="plan-locked-title"
      className="flex flex-col items-center gap-3 rounded-xl bg-card px-5 py-8 text-center shadow-card sm:px-8 sm:py-12"
    >
      <span aria-hidden className="grid size-14 place-items-center rounded-full bg-control">
        <appIcons.lock size={24} />
      </span>
      <h2 id="plan-locked-title" className="text-card-title sm:text-title">
        {date ? t("endedTitle") : t("unpaidTitle")}
      </h2>
      <p className="max-w-130 text-body text-fg-muted">{date ? t("endedBody", { date }) : t("unpaidBody")}</p>
      <Link href={BILLING_PATH} className={cx(buttonStyles(), "mt-1")}>
        {t("action")}
      </Link>
    </section>
  );
}
