import { getLocale, getTranslations } from "next-intl/server";
import { appIcons, buttonStyles } from "@/components/ui";
import { PRO_PATH } from "@/features/billing/billing.constants";
import { dashboardEntry } from "@/features/billing/billing.helpers";
import { getBillingStatus } from "@/features/billing/billing.service";
import { Link } from "@/i18n/navigation";

// The demo's header (design 2g): "Create your assistant" to /pro for an
// account without a dashboard, from tablet up (on a phone the card above the
// businesses carries it); "Your dashboard" for one with, to the state it's
// in, only its icon on a phone. Nothing while the plan can't be read.
export async function DemoEntryButton() {
  const [status, t] = await Promise.all([getBillingStatus(await getLocale()), getTranslations("demo.entry")]);
  if (!status.ok) return null;
  const entry = dashboardEntry(status.value);

  // The wrappers hide a link by width: the button's own display would win
  // over a "hidden" next to it.
  if (entry.kind === "create") {
    return (
      <span className="hidden sm:flex">
        <Link href={PRO_PATH} className={buttonStyles()}>
          {t("create")}
          <appIcons.send size={16} aria-hidden />
        </Link>
      </span>
    );
  }
  return (
    <>
      <Link
        href={entry.href}
        aria-label={t("dashboard")}
        title={t("dashboard")}
        className="grid size-11 shrink-0 place-items-center rounded-full bg-raised text-fg transition-colors duration-120 hover:bg-control sm:hidden"
      >
        <appIcons.overview size={18} aria-hidden />
      </Link>
      <span className="hidden sm:flex">
        <Link href={entry.href} className={buttonStyles({ variant: "secondary", on: "inset" })}>
          <appIcons.overview size={16} aria-hidden />
          {t("dashboard")}
        </Link>
      </span>
    </>
  );
}
