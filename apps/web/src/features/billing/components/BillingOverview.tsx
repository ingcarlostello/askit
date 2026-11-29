import { Database, type LucideIcon, ReceiptText } from "lucide-react";
import { getFormatter, getLocale, getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { billingPlan } from "../billing.helpers";
import { getBillingStatus } from "../billing.service";
import type { BillingPlan } from "../billing.types";
import { BILLING_CARD, BillingPlanCard } from "./BillingPlanCard";
import { BillingTitle } from "./BillingTitle";

export const SIDE_CARD = "min-w-0 grow-4 basis-80 gap-3.5 lg:max-w-115";

// Billing (design 2g): the plan, its state and its dates. Askit shows them;
// the card, the receipts and canceling live in Polar's portal. Beside the plan,
// receipts and refunds, or, once it ended, until when its data is kept. A
// comp account has neither.
export async function BillingOverview() {
  const locale = await getLocale();
  const [status, t] = await Promise.all([getBillingStatus(locale), getTranslations("billing")]);
  const plan = status.ok ? billingPlan(status.value) : null;

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <BillingTitle />
      {plan === null ? (
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      ) : (
        <div className="flex flex-wrap items-start gap-4">
          <BillingPlanCard plan={plan} />
          {plan.kind !== "comp" && <BillingSideCard plan={plan} />}
        </div>
      )}
    </div>
  );
}

async function BillingSideCard({ plan }: { plan: Exclude<BillingPlan, { kind: "comp" }> }) {
  const [t, format, timeZone] = await Promise.all([getTranslations("billing"), getFormatter(), getOwnerTimeZone()]);
  if (plan.kind === "ended") {
    const date = format.dateTime(new Date(plan.dataKeptUntil), { dateStyle: "long", timeZone });
    return (
      <SideCard
        icon={Database}
        title={t("data.title")}
        paragraphs={[t("data.copy", { date, email: CONTACT_EMAIL }), t("data.deletion")]}
      />
    );
  }
  return (
    <SideCard
      icon={ReceiptText}
      title={t("receipts.title")}
      paragraphs={[t("receipts.polar"), t("receipts.refund", { email: CONTACT_EMAIL })]}
    />
  );
}

function SideCard({ icon: Icon, title, paragraphs }: { icon: LucideIcon; title: string; paragraphs: string[] }) {
  return (
    <section aria-labelledby="billing-side" className={cx(BILLING_CARD, SIDE_CARD)}>
      <span aria-hidden className="grid size-11 place-items-center rounded-full bg-control">
        <Icon size={20} />
      </span>
      <h2 id="billing-side" className="text-card-title">
        {title}
      </h2>
      {paragraphs.map((text) => (
        <p key={text} className="text-body-sm text-fg-muted">
          {text}
        </p>
      ))}
    </section>
  );
}
