import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { z } from "zod";
import { AFTER_PAYMENT_PATH, POLAR_SESSION_PARAM, PRO_SETUP_PATH } from "@/features/billing/billing.constants";
import { getBillingStatus } from "@/features/billing/billing.service";
import { SetupStatus } from "@/features/billing/components/SetupStatus";
import { redirect } from "@/i18n/navigation";

type Props = PageProps<"/[locale]/pro/setup">;

// The address and the account's plan decide, before anything renders, whether
// this page or another one opens: a navigation here waits for the API's
// answer (ADR 0005).
export const instant = false;

// The checkout Polar sends the buyer back from; anything else is ignored.
const setupSearchSchema = z.object({ checkout_id: z.uuid().optional().catch(undefined) });

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "pro.setup" });
  return { title: t("metaTitle") };
}

// Design 2g: where Polar's checkout sends the buyer once paid, and where the
// dashboard sends a payment on its way (8.4e).
export default async function ProSetupPage({ params, searchParams }: Props) {
  const { locale } = await params;
  setRequestLocale(locale);
  const search = await searchParams;
  const checkoutId = setupSearchSchema.parse(search).checkout_id ?? null;

  // Polar adds a customer session's token: off the address at once, so it
  // stays out of the history and of any later request.
  if (POLAR_SESSION_PARAM in search) {
    redirect({
      href: { pathname: PRO_SETUP_PATH, query: checkoutId === null ? {} : { checkout_id: checkoutId } },
      locale,
    });
  }
  const status = await getBillingStatus(locale);
  if (status.ok && status.value.access === "open") {
    redirect({ href: AFTER_PAYMENT_PATH, locale });
  }

  return <SetupStatus checkoutId={checkoutId} />;
}
