import { getFormatter, getLocale, getTranslations } from "next-intl/server";
import { appIcons, buttonStyles, Card } from "@/components/ui";
import { PRO_PATH } from "@/features/billing/billing.constants";
import { dashboardEntry } from "@/features/billing/billing.helpers";
import { getBillingStatus } from "@/features/billing/billing.service";
import { Link } from "@/i18n/navigation";
import { PRO_PLAN } from "@/lib/plan.constants";

// Above the demo's businesses (design 2g), for every account without a
// dashboard: create your own assistant, with the price. /pro says what follows,
// "Pro opens soon" included. Nothing while the plan can't be read.
export async function DemoProCard() {
  const locale = await getLocale();
  const [status, t, tBilling, format] = await Promise.all([
    getBillingStatus(locale),
    getTranslations("demo"),
    getTranslations("billing"),
    getFormatter(),
  ]);
  if (!status.ok || dashboardEntry(status.value).kind !== "create") return null;
  const price = format.number(PRO_PLAN.priceMinor / 100, {
    style: "currency",
    currency: PRO_PLAN.currency,
    currencyDisplay: "code",
  });

  return (
    <Card
      tone="dark"
      aria-labelledby="demo-pro-title"
      className="flex flex-wrap items-center gap-x-6 gap-y-4 p-5 sm:px-7 sm:py-6"
    >
      <span aria-hidden className="grid size-14 shrink-0 place-items-center rounded-full bg-lime text-black">
        <appIcons.assistant size={24} />
      </span>
      <div className="flex min-w-0 flex-1 basis-90 flex-col gap-1.5">
        <h2 id="demo-pro-title" className="text-card-title sm:text-title">
          {t("proCard.title")}
        </h2>
        <p className="text-body-sm text-on-inverse/75">{t("proCard.body")}</p>
      </div>
      <div className="flex w-full flex-col items-stretch gap-2 sm:w-auto sm:items-center">
        <Link href={PRO_PATH} className={buttonStyles({ variant: "secondary", on: "inset", size: "lg" })}>
          {t("entry.create")}
          <appIcons.send size={18} aria-hidden />
        </Link>
        <span className="text-center text-caption text-on-inverse/75">{tBilling("price", { price })}</span>
      </div>
    </Card>
  );
}
