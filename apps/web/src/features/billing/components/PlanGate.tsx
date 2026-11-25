import { getLocale } from "next-intl/server";
import type { ReactNode } from "react";
import { sectionPlan } from "../billing.helpers";
import { getBillingStatus } from "../billing.service";
import { PaymentFailedNotice } from "./PaymentFailedNotice";
import { PlanLockedCard } from "./PlanLockedCard";

// Wraps the content of every dashboard section but Billing (design 2g),
// inside its Suspense, so the skeleton still shows at once. Once only Billing
// is open: the section's title and the locked card, and the page never asks
// the API for its data. During a failed renewal's grace: the notice above the
// page. If the plan can't be read, the page as it is, which says what it
// couldn't load. The sections of 8.5 and 8.6 wrap theirs too.
export async function PlanGate({ title, children }: { title: ReactNode; children: ReactNode }) {
  const status = await getBillingStatus(await getLocale());
  const plan = status.ok ? sectionPlan(status.value) : null;

  if (plan?.kind === "locked") {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        {title}
        <PlanLockedCard dataKeptUntil={plan.dataKeptUntil} />
      </div>
    );
  }
  if (plan?.kind === "paymentFailed") {
    return (
      <div className="flex flex-col gap-3 sm:gap-4">
        <PaymentFailedNotice answersUntil={plan.answersUntil} />
        {children}
      </div>
    );
  }
  return children;
}
