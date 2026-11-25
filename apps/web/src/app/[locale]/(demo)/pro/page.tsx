import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { AFTER_PAYMENT_PATH } from "@/features/billing/billing.constants";
import { proPage } from "@/features/billing/billing.helpers";
import { getBillingStatus } from "@/features/billing/billing.service";
import { ProOverview } from "@/features/billing/components/ProOverview";
import { redirect } from "@/i18n/navigation";

type Props = PageProps<"/[locale]/pro">;

// The account's plan decides, before anything renders, whether this page or
// another one opens: a navigation here waits for the API's answer (ADR 0005).
export const instant = false;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "pro" });
  return { title: t("metaTitle") };
}

// Design 2g: the page before Polar's checkout. An account with the dashboard
// goes there; if its plan can't be read, the page still offers Pro and the
// checkout call says what's wrong.
export default async function ProPage({ params }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const status = await getBillingStatus(locale);
  const page = status.ok ? proPage(status.value) : ({ kind: "buy" } as const);

  if (page.kind === "dashboard") {
    return redirect({ href: AFTER_PAYMENT_PATH, locale });
  }
  return <ProOverview page={page} />;
}
