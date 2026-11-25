import { getLocale, getTranslations } from "next-intl/server";
import { getBillingStatus } from "../billing.service";

// Beside the business while the account has Pro (design 2g), comp included.
// Not in the limited dashboard, nor while its plan can't be read. From tablet
// up: on a phone the header has no room left for the business's name.
export async function ProBadge() {
  const [status, t] = await Promise.all([getBillingStatus(await getLocale()), getTranslations("billing")]);
  if (!status.ok || status.value.access !== "open") return null;

  return (
    <span
      title={t("badge")}
      className="hidden h-7 shrink-0 items-center rounded-full bg-lime-pale px-2.5 text-caption font-medium text-fg sm:inline-flex"
    >
      <span className="sr-only">{t("badge")}</span>
      <span aria-hidden>Pro</span>
    </span>
  );
}
