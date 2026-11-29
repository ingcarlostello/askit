import { getFormatter, getTranslations } from "next-intl/server";
import { appIcons, buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { BILLING_PATH } from "../billing.constants";

// Above each dashboard section while a failed renewal is in its 7 days of
// grace (design 2g): until when the link and the widget answer, and Billing.
export async function PaymentFailedNotice({ answersUntil }: { answersUntil: string }) {
  const [t, format, timeZone] = await Promise.all([
    getTranslations("billing.notice"),
    getFormatter(),
    getOwnerTimeZone(),
  ]);
  const date = format.dateTime(new Date(answersUntil), { dateStyle: "long", timeZone });

  return (
    <section role="status" className="flex flex-wrap items-center gap-4 rounded-xl bg-card p-5 shadow-card sm:p-6">
      <span aria-hidden className="grid size-12 shrink-0 place-items-center rounded-full bg-control">
        <appIcons.billing size={20} />
      </span>
      <div className="flex min-w-0 flex-1 basis-80 flex-col gap-1">
        <p className="flex items-start gap-2 text-body font-medium">
          <span aria-hidden className="mt-2 size-2 shrink-0 rounded-full bg-danger" />
          {t("title")}
        </p>
        <p className="text-body-sm text-fg-muted">{t("body", { date })}</p>
      </div>
      <Link href={BILLING_PATH} className={cx(buttonStyles(), "w-full sm:w-auto")}>
        {t("action")}
      </Link>
    </section>
  );
}
