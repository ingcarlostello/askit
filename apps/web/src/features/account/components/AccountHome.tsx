import { getLocale, getTranslations } from "next-intl/server";
import { connection } from "next/server";
import { LoadError } from "@/components/LoadError";
import { billingPlan } from "@/features/billing/billing.helpers";
import { getBillingStatus } from "@/features/billing/billing.service";
import { getBrowserTimeZone } from "@/lib/time-zone";
import { isPaying, zoneGroups } from "../account.helpers";
import { getAccount } from "../account.service";
import { AccountPreferences } from "./AccountPreferences";
import { AccountTitle } from "./AccountTitle";
import { DeleteAccountCard } from "./DeleteAccountCard";
import { NotificationsCard } from "./NotificationsCard";
import { ProfileCard } from "./ProfileCard";
import { YourDataCard } from "./YourDataCard";

export const ACCOUNT_CARDS = "grid items-start gap-3 sm:gap-4 lg:grid-cols-2";

// Account (design 2j), for any account that has or had the dashboard, a
// limited one included: Clerk's profile; the dashboard's language, time zone
// and look, which apply at once; the emails Askit sends; the account's data;
// and deleting it.
export async function AccountHome() {
  const locale = await getLocale();
  const [account, billing, detectedZone, t] = await Promise.all([
    getAccount(),
    getBillingStatus(locale),
    getBrowserTimeZone(),
    getTranslations("account"),
  ]);
  if (!account.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <AccountTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  // Each zone reads with its offset from UTC now, which only the request
  // knows (Cache Components).
  await connection();
  const settings = account.value;
  const zones = zoneGroups(Intl.supportedValuesOf("timeZone"), settings.time_zone, new Date());
  // Until the account saves a language, the page's is its own.
  const preferences = { ...settings, locale: settings.locale ?? (locale === "es" ? "es" : "en") };

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <AccountTitle />
      <div className={ACCOUNT_CARDS}>
        <ProfileCard />
        <AccountPreferences initial={preferences} zoneGroups={zones} detectedZone={detectedZone} />
        <NotificationsCard />
        <YourDataCard timeZone={settings.time_zone ?? detectedZone ?? undefined} />
        <DeleteAccountCard isPaying={isPaying(billing.ok ? billingPlan(billing.value) : null)} />
      </div>
    </div>
  );
}
